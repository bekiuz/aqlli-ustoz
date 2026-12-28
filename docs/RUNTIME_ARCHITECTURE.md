# Aqlli Ustoz — runtime architecture

This note separates the two runtimes present in this repository so that changes are tested and deployed to the correct target.

## 1. Cloudflare Worker (web app and Telegram webhook)

The repository's `wrangler.toml` selects `cloudflare/worker.js` as the Worker entry point and binds the `HISTORY` KV namespace and Workers AI binding.

The Worker currently uses KV for several distinct key families:

- `web:app:html`: HTML served by the `/app` route.
- `history:<telegram-user-id>`: Telegram tutor conversation history, with a 30-day TTL and a bounded recent message window.
- `student:<telegram-user-id>`: validated learner progress.
- `rate:<client-ip>:<minute>`: short-lived request counters.

The Worker also validates Telegram Mini App `initData` before reading or writing learner progress. Keep bot tokens and webhook secrets in Worker secret bindings; never put them in HTML, source files, commits, or client-side configuration.

### Safe Worker change checklist

1. Read the route and binding code in `cloudflare/worker.js` and `wrangler.toml`.
2. Add dependency-free tests for pure validation/serialization helpers where possible.
3. Check missing bindings and malformed requests explicitly.
4. Verify that Telegram Mini App requests fail closed when signature or timestamp validation fails.
5. Do not deploy or change Worker secrets without explicit owner approval.

## 2. Python Telegram bot

The Python bot is a separate runtime started with `python bot/main.py` after installing `requirements.txt` and configuring the local environment.

The open history-store work is on a pull-request branch, not automatically part of `main`. Its proposed `bot/history_store.py` implementation keeps a bounded in-process cache (up to 2,000 active users and 10 complete user/assistant exchanges per user) and includes standard-library unit tests.

Important limitation: an in-process cache is not durable. It is cleared when the Python process restarts and is not shared between multiple bot instances. Do not describe it as persistent database storage.

### Safe Python change checklist

1. Run `python -m compileall -q bot`.
2. Run `python -m unittest discover -s tests -v`.
3. Keep tests independent of Telegram tokens and AI provider keys.
4. Treat the in-memory store as a bounded cache only; durable storage requires a separately designed and reviewed backend.

## 3. Which runtime should a change target?

| Change | Runtime |
|---|---|
| Telegram webhook, Mini App progress, KV history, Workers AI | Cloudflare Worker |
| aiogram handlers and local Python bot process | Python bot |
| Browser interface served at `/app` | Cloudflare Worker + stored HTML |
| Python history-store unit tests | Python bot feature branch |

The two runtimes have different persistence and deployment behavior. A successful Python test does not prove the Cloudflare Worker is healthy, and a Worker health response does not prove the Python bot is running.

## 4. Current verification boundary

This document records the source configuration and code paths inspected on 2026-12-28. It does not claim a live Telegram test, a production health check, or a deployment. Those require separate explicit verification.
