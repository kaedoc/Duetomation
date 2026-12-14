# Duetomation (Duet2api) — Project overview

**English** | [日本語](README.ja.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

This page is a project overview, not a complete translation. Follow the linked primary documentation (`README.md`, `API.md`, and `OPERATIONS.md`) for detailed commands and current behavior.

Duetomation (Duet2api, also known in Korean as `듓동화`, `듓쫀쿠`, or `듓2api`) is a zero-dependency Python gateway for Claude Duet that provides a local OpenAI-compatible HTTP API, CLI, and stdio MCP server on macOS and Linux.

## What it provides

- **Duet2api local HTTP gateway (`python3 duet2api.py`)**: Serves loopback `/v1/models`, `/v1/chat/completions`, and `/v1/responses` on `http://127.0.0.1:8087/v1` with model IDs `duet2api` and `duetomation`, backed by isolated per-account browser pools.
- **Connector, CLI, and stdio MCP (`client.py`)**: Supports multi-worker connector dispatch, local stdio MCP integration, and bounded workspace read/search/edit/command tools ([WORKSPACE.md](../../WORKSPACE.md)).

## Getting started

Requires Python 3.10+ on macOS or Linux (no external Python server packages required), plus Node.js 22+ and Chrome or Chromium for browser mode. Run `python3 duet2api.py` from the repository root for interactive setup, or automate with `setup --url "https://claude.ai/duet/chan_YOUR_PRIVATE_CHANNEL"`, `login`, `allow-claude-plan` (explicit owner approval on a local terminal), and `serve`. Local owner requests authenticate with `~/.duetomation/owner.key`.

## Support and limits

- Supports macOS and Linux only (Windows is not supported).
- Requires a **private single-owner Duet channel** (refuses shared channels or pre-existing web UI drafts), and the **shared subscription billing gate starts blocked** until explicitly approved on a local terminal (`python3 -B duet2api.py allow-claude-plan`).
- Browser mode uses dedicated isolated profiles (without importing personal browser cookies) and routes exclusively to Claude Duet.
- Completed text replies are buffered and returned as JSON or SSE (not live token streaming). Tool calling, image inputs, token usage reporting, and server-chained `previous_response_id` are rejected up front.

## Frequently asked questions

### Does Duet2api work with standard OpenAI SDK clients?

Yes. Point any OpenAI-compatible client to `base_url="http://127.0.0.1:8087/v1"` with the key from `~/.duetomation/owner.key` and model `duet2api` or `duetomation`. The `openai` Python package is a client-only optional dependency.

### Why is `allow-claude-plan` required before serving browser requests?

The shared subscription gate starts blocked by policy. Only explicit owner confirmation in a local terminal (`python3 -B duet2api.py allow-claude-plan`) enables dispatching requests through a shared Claude subscription; requests and connector tools cannot enable it.

## Documentation & Related repositories

- [README](../../README.md)
- [API contract and client examples](../../API.md)
- [Operations (install, restart, recovery)](../../OPERATIONS.md)
- [Workspace tools and permission levels](../../WORKSPACE.md)
- [Third-party notices](../../THIRD_PARTY_NOTICES.md)
- [License](../../LICENSE)
- [Musemation · Muse2api (뮺동화)](https://github.com/remorser58/Musemation) — Meta Muse gateway
- [Dotomation (닷동화)](https://github.com/remorser58/dotomation) — Dots agent coordination toolkit
- [Gemination (제미네이션)](https://github.com/remorser58/gemination) — Gemini Web and local MCP connector
