# FormaForge cumulative handoff

## 2026-12-08 — Phase 1 foundation

Repository started empty (no commits, no remote refs reported). Work is on `feat/v0.1.0-foundation`. No default-branch merge, release publication, push or remote ZimaOS deployment was performed. All implementation files are new; generated data, test screenshots, environment files and dependency installations are ignored.

### Implemented

- FastAPI API and production static serving; SQLAlchemy SQLite WAL store, Alembic migration, FTS5 with triggers, validated settings/search, same-origin/optional token writes.
- Stable UUID identities, preserved raw records and unknown fields, content-hash revisions, source attribution, atomic provider transactions, duplicate/conflict handling and retained local data on failures.
- Live WFCD Primary/Mods/Arcanes ingestion and patch archive. Independent adapters for Wiki, Public Export and official reference pages with policy-aware bounded HTTP, retries, ETag/Last-Modified cache and safe errors.
- Manual UI/API sync; initial/six-hour scheduling; single process writer lock; one download and one awaited import worker; interrupted-job recovery through safe reruns.
- Responsive dark/light React/Tailwind UI: dashboard, global search, category browser, equipment/mod/arcane detail, rank descriptions, sources/revisions, patch archive, settings, sync health, local research notes and unsupported mechanics catalog.
- PWA manifest and original SVG/192px/512px icons; service worker for previously visited same-origin pages/API results. Native offline database reads remain available for all imported records.
- Docker multi-stage build, non-root/read-only service, 1 CPU/512 MB defaults, health check, persistent volume and backup CLI. Linux development, NPM reverse proxy, backup/restore, source/asset and verification documentation. AGPL-3.0-only original code with third-party notices.

### Live evidence

Native and isolated Docker imports both produced **197 Primary + 1,809 Mods + 172 Arcanes = 2,178 normalized items**, plus **914 patch records**. Native second sync produced **0 changed items**, unchanged counts and **0 detected duplicate conflicts**. Three sources were unavailable/blocked, so the run is honestly marked partial; no fully successful all-provider timestamp is fabricated. Last successful timestamps remain per provider.

Latest provider-known patch: **Hotfix 44.1.4**, 2026-10-27. This is not independent confirmation of the latest game build. Five healthy source adapters: three WFCD categories, WFCD patchlogs and official updates HTML reference. Zero Wiki page records, zero imported Public Export manifest records, zero cached equipment images.

Endpoint details and initial retrieval hashes are in DATA_SOURCES.md and source-probe.json. Wiki capability response identified MediaWiki/Bucket/Scribunto and CC BY-NC-SA 3.0, but robots disallows API crawling. The initial capability request preceded interpretation of robots; subsequent code correctly refuses it. Public Export index and official drop page were reachable in initial probes but production adapters stop on unavailable robots policy at their origin/redirect. No restriction bypass was attempted.

### Verification

- **pytest: 27 passed**, including migration upgrade/downgrade, normalization, provenance/revisions, idempotency, duplicates, failed-provider isolation/rollback, search/API validation, compatibility, offline local reads, inert Wiki parsing, policy/cache/retry/size handling, Public Export synthetic parser, process lock and backup snapshot.
- **Ruff:** lint and format checks passed.
- **Vitest: 3 passed** (rendering/detail, error state, theme/mobile navigation).
- **TypeScript/Vite production build:** passed. Approximately 220 kB JavaScript / 70 kB gzip, 19 kB CSS / 5 kB gzip; exact hash/size may vary by build runtime.
- **Playwright: 2 passed**, desktop 1440×1000 and mobile 390×844: health, search, details, sync dashboard, no horizontal overflow and offline reload. Also run against the isolated Docker service. System Chromium was used via `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium` after the Playwright browser download stalled; no OS package installation.
- **Docker:** Compose validation, image build, real container startup and health passed. A fresh isolated volume imported real records; recreate preserved them. Inspected limits: 536870912 memory bytes, 1000000000 NanoCPUs, read-only root, non-root user. Online backup returned SQLite `integrity_check = ok` with matching category counts.
- **Dependency audits:** npm audit and Python runtime pip-audit reported zero known vulnerabilities after upgrading Vite/Vitest/FastAPI/Starlette. Container OS image scanning was not performed.
- **Visual QA:** inspected dark desktop and mobile screenshots with real source artwork; inspected light theme. Automated axe found no dark-theme violations; a light pagination contrast issue was corrected and rechecked. Gradient/symbol contrast remains an incomplete automated check, not a claimed full accessibility certification.

Warnings: Node 26 emits module.register deprecation warnings; reference deployment Node is 24. Starlette emits a TestClient/httpx deprecation warning; tests still pass. Actual ZimaOS, Nginx Proxy Manager, iOS install behavior, native ARM hardware and end-to-end restore rehearsal were not tested.

### Known gaps and risks

1. **Wiki core integration incomplete:** policy blocks live content. MediaWiki discovery/revision/redirect/change/image request contracts and inert template/section parsing exist, but no durable Wiki cursor, live infobox/rank/Lua/Bucket normalization or page imports. Operator permission and schema validation are next prerequisites.
2. No damage formulas, build optimization, mod-slot/capacity validation, Forma planner or gameplay-verified rules. Build workspace stores only device-local research notes; calculator domains return unsupported.
3. Only Primary/Mods/Arcanes are normalized. Mod compatibility remains a source label. Conditional prose, interactions and unsupported fields remain preserved raw data. Displayed names can duplicate legitimately across different stable source IDs.
4. Public Export manifest retrieval is not live verified; official drop tables are not normalized. Official updates are cached HTML references. Patch matching to individual equipment is only present if upstream supplies it.
5. No local image caching permission established; artwork links to WFCD CDN and falls back to a neutral placeholder. Offline browser screenshots may show placeholders; source metadata remains available.
6. No provider deletion/tombstone policy, field-level conflict reconciliation, schema-specific staleness engine or retention pruning. HTTP cache/revision storage requires disk monitoring. Failed/conflicting record metrics are null when only source-level failures are known.
7. No accounts or public-hosting security gateway. Default loopback, optional mutation token and proxy protection are documented. Public reads, external image requests and separately licensed source data must be considered before publication.
8. Browser cache covers visited GET URLs, not the whole server DB; stale cached health/source status is explicitly possible offline. No base-path deployment support.

### Reproducible launch

```bash
# From /home/zero/FormaForge
cp .env.example .env
docker compose up -d --build
# http://localhost:7865
```

Native:

```bash
cd /home/zero/FormaForge/frontend
npm ci
npm run build
cd ../backend
uv sync --frozen
uv run uvicorn app.main:app --host 127.0.0.1 --port 7865 --workers 1
```

Local verified dataset remains under `/home/zero/FormaForge/data/` (ignored). QA volume is `formaforge-qa_formaforge-data`, isolated from default deployment. Temporary QA services are stopped at handoff; no dataset is committed.

### Next phase

Prioritize permitted Wiki integration and normalized units/provenance/compatibility. Establish rights and supported Bucket/Lua/export interfaces with the Wiki operator. Build durable incremental cursors and meaningful parser fixtures from permitted samples; reconcile variants and attacks before implementing any calculation. Then add server-side loadout drafts and a narrowly scoped, independently tested first damage rule. Preserve all permanent requirements in AGENTS.md.

### File map

- Root: README, AGENTS, ROADMAP, CHANGELOG, CONTRIBUTING, SECURITY, LICENSE, THIRD_PARTY_NOTICES; Dockerfile, Compose, .env.example, ignore files and GitHub CI.
- `backend/app/`: config, db, models, schemas, engine contracts, sync worker, process lock, CLI and API; adapters for HTTP, WFCD, Wiki and references.
- `backend/alembic/`: migration environment and 0001 initial schema/FTS triggers; pyproject/uv.lock and fixture-based tests.
- `frontend/`: package/lock, Vite/TypeScript/Playwright configs, React application/styles/types/storage, tests, original icons/manifest/service worker.
- `scripts/`: policy-gated source investigation and Docker smoke.
- `docs/`: architecture, schemas, sources, Wiki, mechanics verification, asset licensing, deployment/development/testing, source probe and this cumulative handoff.
