# FormaForge

**The science behind the Arsenal.**

A self-hosted Warframe equipment database and evidence-first foundation for an interactive Arsenal, mathematical optimizer, simulator and Forma planner. Original application code is AGPL-3.0-only. This is an independent community project, not affiliated with Digital Extremes.

## v0.1.0 foundation

Working: real WFCD primary weapon, mod and arcane ingestion; SQLite WAL/FTS5; revision provenance; searchable API and responsive browser; patch archive; independent source health; manual/six-hour scheduled synchronization; dark/light themes; local research notes; offline cached reads; installable PWA metadata; Docker deployment and backups.

**Not implemented:** damage formulas, generated builds, gameplay verification, mod-slot validation, Forma calculations, complete equipment categories, or live Wiki content extraction. The Wiki remains a core planned source, but current robots policy disallows API crawling. Capability contracts and extraction tests do not establish live integration. See [Wiki integration](docs/WIKI_INTEGRATION.md).

A live run on 2026-12-08 imported **197 primary weapons, 1,809 mods, 172 arcanes and 914 patch records**. These counts describe that retrieval, not bundled data. No game data or copyrighted artwork is shipped in the repository or image. Runtime retrieval requires network access; local stored records remain readable without it. Equipment artwork links to WFCD's documented CDN; missing images use a neutral placeholder.

## Quick start

Requires Docker Engine and Docker Compose v2:

```bash
cp .env.example .env
docker compose up -d --build
```

Open **http://localhost:7865**. Initial synchronization starts automatically. Inspect progress under **Synchronization**. Defaults bind to loopback, allocate one CPU/512 MB, and persist records in the `formaforge-data` named volume. Set `PORT`, `STORAGE_DIR`, limits and other options in `.env`.

For native Linux development:

```bash
cd frontend
npm ci
npm run build
cd ../backend
uv sync --frozen
uv run uvicorn app.main:app --host 127.0.0.1 --port 7865 --workers 1
```

Node 24 LTS and Python 3.13 are the reference runtimes. No AI model, GPU or paid service is needed. [Development](docs/DEVELOPMENT.md) covers Vite hot reload, configuration and tests.

## Repository map

```text
backend/app/          FastAPI, models, schemas, sync, calculation contracts
backend/app/adapters Independent HTTP, WFCD, MediaWiki and reference adapters
backend/alembic/      Versioned migration and FTS triggers
backend/tests/        Synthetic fixtures and offline tests
frontend/src/         React/TypeScript application, themes, rendering tests
frontend/public/      Original icon, PWA manifest and service worker
frontend/e2e/         Playwright desktop/mobile/offline smoke tests
scripts/              Source investigation and Docker smoke check
docs/                 Architecture, sources, licensing, operations and handoff
```

Read [Architecture](docs/ARCHITECTURE.md), [Data sources](docs/DATA_SOURCES.md), [Deployment](docs/DEPLOYMENT.md), [Testing](docs/TESTING.md), [Asset licensing](docs/ASSET_LICENSING.md), [Roadmap](ROADMAP.md), and the cumulative [Handoff](docs/HANDOFF.md).

Original source and third-party content are separate: AGPL does **not** relicense Warframe assets, game text, or Wiki contributions. Do not redistribute a populated database or asset bundle without reviewing those rights.
