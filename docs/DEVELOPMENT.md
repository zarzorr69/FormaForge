# Native Linux development

Reference runtimes: Python 3.13, Node 24 LTS, uv and npm. Lockfiles: backend/uv.lock and frontend/package-lock.json. Python supports >=3.12,<3.15; tests in this session used 3.13. Do not install unrelated OS packages or change the desktop.

## API and production UI

From the repository root:

```bash
cd frontend
npm ci
npm run build
cd ../backend
uv sync --frozen
uv run uvicorn app.main:app --host 127.0.0.1 --port 7865 --workers 1
```

The app migrates the DB on startup and schedules initial synchronization. Open http://localhost:7865. The default native data directory is `../data` relative to the backend working directory. Do not run the CLI sync concurrently with the server: the process lock intentionally rejects it.

## Hot reload

Run the API as above. In another terminal:

```bash
cd frontend
npm run dev
```

Open the Vite address printed in the terminal (normally http://localhost:5173). `/api` is proxied to 127.0.0.1:7865. Service-worker registration runs only in production builds; offline PWA tests must use the built UI.

## Manual sync and backup

With server running:

```bash
curl -X POST http://127.0.0.1:7865/api/sync
```

If FF_ADMIN_TOKEN is set, supply `Authorization: Bearer <your-token>`, or enter it in UI Settings. Do not log or commit the token. With server stopped:

```bash
cd backend
uv run python -m app.cli sync
```

Backup can run while the API is running:

```bash
cd backend
uv run python -m app.cli backup --output ../backups/formaforge.db
```

The destination must not already exist. Use distinct backup names.

## Environment

Native variables use the `FF_` prefix; the root `.env.example` contains **Compose substitution variables**, not a file automatically read by the native app.

| Variable | Default | Purpose |
|---|---|---|
| FF_DATA_DIR | ../data | SQLite and persistent HTTP cache |
| FF_STATIC_DIR | ../frontend/dist | Built frontend |
| FF_AUTO_SYNC | true | Enable periodic scheduling |
| FF_SYNC_INTERVAL_HOURS | 6 | Initial interval, overridden by saved UI setting |
| FF_REQUEST_TIMEOUT | 30 | HTTP timeout seconds |
| FF_REQUEST_DELAY | 1 | Serial request pacing seconds; minimum .25 |
| FF_MAX_DOWNLOAD_BYTES | 20000000 | Maximum decompressed response bytes |
| FF_ADMIN_TOKEN | empty | Optional bearer token for mutations |

CPU/memory constraints are enforced by Compose only. The application deliberately runs one sync and download at a time; these bounds are not increased through configuration. SQLite WAL allows concurrent readers. No background optimizer, LLM or GPU workload exists.

Tests and formatting:

```bash
cd backend
uv run pytest -q
uv run ruff check app tests
uv run ruff format --check app tests alembic
cd ../frontend
npm test
npm run build
npm run test:e2e
```

Playwright requires its Chromium browser (`npx playwright install chromium`, no automatic system dependencies). See TESTING.md. Source investigation is opt-in: from backend run `uv run python ../scripts/investigate.py`; it honors current robots and writes fresh metadata, never fixture records.
