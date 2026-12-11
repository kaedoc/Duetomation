"""Offline observations of two isolated loopback interfaces and one ledger."""
import http.client
import json
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import server


class LinkStatusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.now = 1800000000
        self.model, = server.MODELS
        self.auth = server.keys(self.home, create=True)
        self.db = server.Ledger(self.home / "jobs.sqlite3", clock=lambda: self.now, create=True)
        self.db.set_plan_consent(True)  # Disposable synthetic test ledger only.
        self.endpoints = {}
        for name in ("owner", self.model):
            srv = server.Endpoint(0, self.db, {name:self.auth[name]}, name == "owner")
            self.endpoints[name] = srv
            threading.Thread(target=srv.serve_forever, args=(.01,), daemon=True).start()
            self.addCleanup(srv.server_close)
            self.addCleanup(srv.shutdown)

    def call(self, path, data=None, status=200, bad_auth=False):
        name = "owner" if data is None else self.model
        token = "wrong" if bad_auth else self.auth[name]
        conn = http.client.HTTPConnection("127.0.0.1", self.endpoints[name].server_port, timeout=3)
        try:
            body = None if data is None else json.dumps(data).encode()
            conn.request("GET" if body is None else "POST", path, body,
                         {"Content-Type":"application/json", "Authorization":"Bearer " + token})
            resp = conn.getresponse()
            raw = resp.read()
            self.assertEqual(resp.status, status, raw[:150])
            return json.loads(raw) if raw else None
        finally:
            conn.close()

    def assert_seen(self, worker=None, reply=None, transport="connector"):
        self.assertEqual(self.call("/v1/capabilities")["connection"],
                         {"transport":transport, "worker_seen_at":worker, "reply_seen_at":reply})

    def test_authenticated_contact_only(self):
        self.assert_seen()
        self.call("/work/reserve", {}, 401, bad_auth=True)
        self.call("/work/reserve", {"bad":"request"}, 400)
        self.call("/work/receive", {"id":"a", "ticket":"b"}, 409)
        self.call("/mcp", {"jsonrpc":"2.0", "method":"initialize"}, 202)
        rpc = {"jsonrpc":"2.0", "id":1, "method":"initialize"}
        self.call("/mcp", dict(rpc, params={"protocolVersion":[]}))
        self.call("/mcp", dict(rpc, method="tools/list"))
        self.call("/mcp", dict(rpc, method="tools/call", params={"name":"bad"}))
        self.assert_seen()
        self.call("/mcp", dict(rpc, params={"protocolVersion":"2025-06-18"}))
        self.assert_seen(self.now)
        self.now += 5
        self.assertFalse(self.call("/work/reserve", {})["available"])
        self.assert_seen(self.now)

    def start_job(self):
        self.db.submit("probe", {"model":self.model, "prompt":"synthetic"})
        offer = self.call("/work/reserve", {})
        proof = {field:offer[field] for field in ("id", "ticket")}
        self.call("/work/receive", proof)
        return proof

    def report(self, mcp, data):
        if mcp:
            rpc = {"jsonrpc":"2.0", "id":7, "method":"tools/call",
                   "params":{"name":"report", "arguments":data}}
            result = self.call("/mcp", rpc)["result"]
            self.assertFalse(result["isError"])
            return json.loads(result["content"][0]["text"])
        return self.call("/work/report", data)

    def check_report(self, mcp):
        proof = self.start_job()
        self.assert_seen(self.now)
        data = dict(proof, outcome="completed", output="synthetic reply")
        self.now += 1
        self.assertFalse(self.report(mcp, data)["replay"])
        answered = self.now
        self.assert_seen(answered, answered)
        self.now += 1
        self.assertTrue(self.report(mcp, data)["replay"])
        self.assert_seen(self.now, answered)
        fresh = server.Ledger(self.db.path)
        self.assertIsNone(server.connection_status(fresh).snapshot("connector")["reply_seen_at"])

    def test_http_reply_and_replay(self):
        self.check_report(False)

    def test_mcp_reply_and_replay(self):
        self.check_report(True)

    def test_rejected_mcp_and_failed_outcome(self):
        proof = self.start_job()
        prior = self.now
        self.now += 2
        bad = dict(proof, ticket="invalid", outcome="completed", output="forged")
        rpc = {"jsonrpc":"2.0", "id":7, "method":"tools/call",
               "params":{"name":"report", "arguments":bad}}
        self.assertTrue(self.call("/mcp", rpc)["result"]["isError"])
        self.assert_seen(prior)
        self.report(True, dict(proof, outcome="failed"))
        self.assert_seen(self.now)

    def test_require_idle_rejects_incomplete_jobs_before_binding(self):
        args = SimpleNamespace(port=0, chat_wait=0, require_idle=True, workspace=None,
                               duet_cap=None)
        job, _ = self.db.submit("probe", {"model":self.model, "prompt":"synthetic"})
        with patch("server.Endpoint", side_effect=RuntimeError("would bind")) as bind:
            for phase in ("queued", "offered", "running"):
                self.assertEqual(self.db.get(job["id"])["state"], phase)
                with self.assertRaisesRegex(SystemExit, "미완료 작업"):
                    server.run(args, self.home)
                bind.assert_not_called()
                if phase == "queued":
                    ticket = self.db.offer(self.model)["ticket"]
                elif phase == "offered":
                    self.db.accept(self.model, job["id"], ticket)
            self.db.finish(self.model, job["id"], ticket, "completed", "done")
            with self.assertRaisesRegex(RuntimeError, "would bind"):
                server.run(args, self.home)
            bind.assert_called_once()

    def test_blocked_consent_does_not_signal_a_worker(self):
        self.db.set_plan_consent(False)
        self.call("/work/reserve", {}, 403)
        self.assert_seen()
        self.assertEqual(self.call("/v1/capabilities")["duet_billing"], "blocked")
