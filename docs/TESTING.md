# Testing and evidence boundaries

Backend tests are offline and use an isolated temporary SQLite directory. Equipment records say SYNTHETIC TEST FIXTURE ONLY. Mocked HTTP transport makes tests deterministic. No fixture is written into runtime `data/`.

```bash
cd backend
uv sync --frozen
uv run pytest -q
uv run ruff check app tests
uv run ruff format --check app tests alembic
cd ../frontend
npm ci
npm test
npm run build
```

Coverage includes migration idempotency/WAL/FTS, source parsing/normalization, unknown fields, duplicates/conflicts, raw revision provenance, atomic failure rollback, stable identity, compatibility/ranks, API/search validation, mutation authorization/origin, interrupted jobs, source isolation, conditional HTTP cache, policy blocking, request size/retry bounds, inert Wiki parsing and online backup.

Frontend Vitest covers real-record rendering using a labeled synthetic response, detail display, API errors, themes and navigation. It isolates device storage from Node's experimental implementation. These tests do not establish external image availability or gameplay correctness.

## Browser integration

Start the built frontend through the API with a real synchronized database first. Then:

```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```

`FF_TEST_URL` overrides the default http://127.0.0.1:7865. Tests run desktop 1440×1000 and mobile 390×844, exercise health/search/details/source status, check horizontal overflow, capture ignored runtime screenshots, and disconnect the browser to verify cached application/data reads after reload. This suite intentionally needs a live-imported database and is separate from offline fixture tests. It does not run synchronization or alter production records.

## Docker

```bash
./scripts/docker-smoke.sh
```

This validates Compose, builds/starts a local container and verifies health. It does not delete volumes. Use a separate project/port/storage for isolated QA. Host engine availability and registry access can prevent a Docker build; report that explicitly instead of claiming success.

Dependency audits: `npm audit`; Python runtime export with `uv export --frozen --no-dev --no-hashes` followed by `pip-audit`. Audits are advisory snapshots, not proof of complete security. Playwright browser binary downloads are local development dependencies; no host system packages are installed automatically.

See HANDOFF.md for exact results of the completed session. Test success never upgrades Documented mechanics to Verified.

When using an already installed Chromium instead of downloading a browser:

```bash
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm run test:e2e
```

This session used that option after the browser download stalled. No OS dependencies were installed.
