"""Duet job preconditions against a real owner listener and one disposable ledger."""
from ledger import Ledger
from test_api import APIHarness


class JobTransportTests(APIHarness):
    def use_pool(self, second: str) -> str:
        self.owner.store = Ledger(self.db.path, browser_binding={"default": "a" * 64, "blue": second * 64})
        return self.call("/v1/capabilities")["transport"][self.model]

    def test_new_pool_with_same_account_and_consent_cannot_store_old_prompt(self) -> None:
        first = self.use_pool("b")
        epoch = self.call("/v1/capabilities")["duet_consent_epoch"]
        headers = {"X-Duet-Consent": epoch}
        request = {**self.job, "account": "blue", "expected_transport": first}
        second = self.use_pool("c")
        self.assertNotEqual(first, second)
        self.assertEqual(self.call("/v1/capabilities")["duet_consent_epoch"], epoch)

        refusal = self.call("/v1/jobs", request, key="pending", hdr=headers, status=409)
        self.assertEqual(refusal["error"]["code"], "duet_transport_changed")
        with self.db.tx(read_only=True) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM jobs").fetchone()[0], 0)

        current = {**request, "expected_transport": second}
        accepted = self.call("/v1/jobs", current, key="pending", hdr=headers, status=201)
        self.assertEqual((accepted["transport"], accepted["account"]), (second, "blue"))
        self.assertEqual(self.call("/v1/jobs", current, key="pending", hdr=headers), accepted)
        self.assertEqual(self.call("/v1/quota")[self.model]["active"], {"queued": 1})

    def test_replay_cannot_relabel_an_earlier_pools_receipt(self) -> None:
        first = self.use_pool("b")
        request = {**self.job, "expected_transport": first}
        accepted = self.call("/v1/jobs", request, key="same", status=201)
        second = self.use_pool("c")
        for expected in (first, second):
            with self.subTest(expected=expected):
                reply = self.call("/v1/jobs", {**request, "expected_transport": expected}, key="same", status=409)
                self.assertEqual(reply["error"]["code"], "duet_transport_changed")
        self.assertEqual(self.call("/v1/jobs/" + accepted["id"])["transport"], first)
        self.assertEqual(self.call("/v1/jobs", self.job, key="same"), accepted)

    def test_invalid_pin_and_revoked_epoch_never_create_jobs(self) -> None:
        original = self.use_pool("b")
        stale = self.db.policy_snapshot()["duet_consent_epoch"]
        self.db.set_plan_consent(False)
        self.db.set_plan_consent(True)
        error = self.call("/v1/jobs", {**self.job, "expected_transport": original}, key="stale",
                          hdr={"X-Duet-Consent": stale}, status=403)
        self.assertEqual(error["error"]["code"], "duet_consent_changed")
        self.call("/v1/jobs", {**self.job, "expected_transport": None}, key="null", status=400)
        self.owner.store = self.db
        error = self.call("/v1/jobs", {**self.job, "expected_transport": original}, key="switched", status=409)
        self.assertEqual(error["error"]["code"], "duet_transport_changed")
        self.assertFalse(self.worker("reserve", {})["available"])
        self.assertEqual(self.call("/v1/quota")[self.model]["active"], {})
