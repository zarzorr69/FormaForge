# FormaForge agent contract

Repository: https://github.com/zarzorr69/FormaForge. Tagline: **The science behind the Arsenal.**

Read this file, README.md, docs/HANDOFF.md and relevant source/schema/verification documentation before changes. Inspect current code and git state; preserve user changes. This contract records permanent requirements, including future features: it is not a claim of implementation. Keep completed functionality distinct from architecture. Do not merge the default branch, publish releases or deploy to the remote ZimaOS server without a later explicit instruction. Phase 1 branch: `feat/v0.1.0-foundation`.

## Permanent product and platform requirements

Build a production-quality, open-source, self-hosted Warframe equipment database, interactive Arsenal, mathematical build optimizer, damage simulator, Forma planner and continuously updated knowledge engine. Recommend mathematically justified builds, never popularity as proof.

- Completely self-hostable; no mandatory subscriptions, cloud services, AI, GPU or automatic LLM downloads.
- Native Linux development; Docker Compose compatible with ZimaOS; responsive desktop/tablet/mobile; installable PWA.
- Lightweight runtime, configurable CPU/memory limits and storage/listening port (initial default 7865); persistent local database and offline access to previously synchronized information.
- Modular extensible architecture; manual UI/API and automatic sync; default interval six hours; configurable intervals.
- Never fabricate statistics, formulas, interactions, source availability, test/build results or independent verification.
- Stack: React, TypeScript, Vite, Tailwind CSS; Python, FastAPI, SQLAlchemy, Alembic, SQLite WAL and FTS5, Pydantic; pytest, Vitest, Playwright; Docker Compose. Pin maintained stable dependency versions and commit lockfiles.

## Sources and Wiki

Investigate and integrate independently: official https://wiki.warframe.com/, WFCD/warframe-items, WFCD/warframe-patchlogs, https://www.warframe.com/updates, https://www.warframe.com/droptables, Digital Extremes Public Export manifests/data. Verify actual availability, schemas, licensing, restrictions and retrieval limits. Never invent endpoints or bypass restrictions. Retain the last valid local dataset when a provider is unavailable. Do not let one provider failure break the application.

The official Wiki is a primary knowledge/mechanics reference, not just a hyperlink. Investigate supported MediaWiki, Cargo or other structured interfaces. Implement where permitted and supported: page discovery/retrieval; revision tracking; redirect resolution; incremental sync; equipment infoboxes; mod stats/ranks; special weapon traits; ability descriptions/scaling; arcane effects/activation; interactions/exceptions; known bugs; patch history; image discovery/caching; attribution; conditional HTTP/cache; rate limits; retries/exponential backoff. Respect robots.txt, API policies, copyright and asset licensing. A capability fixture does not prove live support. Do not relax the policy gate to make a test pass. Current Wiki restrictions are recorded in docs/WIKI_INTEGRATION.md.

## Knowledge and mechanics

Maintain three separate layers:
1. Raw: original records, revisions, timestamps, URLs, permitted cached content.
2. Structured: normalized equipment, mods, abilities, arcanes, traits, restrictions and relationships; retain unknown fields.
3. Executable: versioned validated mathematical rules. Never execute formulas, Lua, templates or code extracted from a source.

Each future mechanical rule requires a unique ID, applicable equipment/game versions, source references, formula or implementation ID, exceptions, verification status and regression tests. Status vocabulary: **Verified, Documented, Experimental, Conflicting, Outdated, Unknown**. Documentation-only mechanics are not independently tested.

Establish modular interfaces for base/elemental/physical damage, critical chance/tiers/damage, multishot, status chance, proc weighting, DOT, faction/headshot multipliers, armor mitigation/stripping, vulnerability, conditional damage, Gun Condition Overload, combo, heavy attacks, Tennokai, attack speed, charge/beam mechanics, ability scaling, energy economy, survivability, attenuation, arcane activation, weapon exceptions, Incarnon evolutions, companions and full-loadout synergies. Unsupported calculations must explicitly return unsupported, never dummy numbers. Distinguish additive buckets, independent multipliers, conditional effects, separate damage instances and effective DPS improvements.

## Equipment and mod schema coverage

Stable internal identifiers, not names alone. Preserve unknown fields. Extensible categories: Warframes/Primes; primary, secondary, melee, exalted and Incarnon weapons/evolutions; companions/weapons; Archwings/Archguns/Archmelee; Necramechs; Railjack/Plexus; K-Drives; Amps; Operator/Drifter upgrades; Helminth; Focus; mods/Rivens; arcanes; Archon Shards; equipment-specific upgrades and other discovered moddable systems. Support multiple firing modes, alternate attacks, variants, innate elements, forced status, special passives and specific restrictions.

Mod records must accommodate name/artwork, description, rank-specific stats, maximum rank, drain, polarity, rarity, compatibility, exclusions, set bonuses, conditional effects, activation, stacks, duration, acquisition, sources, patch history and verification. Include regular, Primed, Galvanized, Archon, Corrupted, Amalgam, Augment, Riven, Exilus, Aura, Stance, Tennokai and future categories. Do not assume all effects are scalar or that compatibility labels are resolved restrictions.

## Future optimization requirements

Support cold start, first shot/kill, full stacks, sustained/burst DPS, TTK, ramp-up, status frequency, DOT, crowd clearing, survivability, energy sustainability, ability coverage, owned mods, budget alternatives, minimum Forma, shared polarity configurations, factions/universal builds, Steel Path, endurance, bosses and full loadouts. Explain each recommendation's benefit, sacrifice and conditions. Theoretical DPS is not verified gameplay performance.

## UI and synchronization

Original polished Arsenal-inspired identity without copying proprietary interface assets. Responsive sidebar, global search, dashboard, equipment/mod/arcane databases, details, source references, patch history, sync status, settings, build workspace and Mechanics Codex foundations, dark/light themes, mobile navigation, loading/empty/error states. Cards use actual permitted artwork; never generated substitutes or fabricated statistics. Explicit neutral placeholder when unavailable.

Dashboard must expose last success, current progress, source health, equipment/mod/arcane counts, changed/failed/conflicting records, cached images, DB size, known game version, manual sync and intervals. Represent unavailable measurements explicitly; source failure counts are not failed-record counts. Sync non-blocking, resumable where practical, rerunnable and atomic where practical. No secrets/raw internal errors in ordinary UI.

## Resource, deployment and safety

Bound sync/download concurrency, timeouts, persistent caches, CPU/memory; no uncontrolled parallelism or unnecessary workloads. Graceful shutdown, health checks, database backups. Do not modify the host OS/install unrelated system packages. Provide Dockerfiles, Compose, .env.example, persistent volumes, checks, native/production startup, backup/restore, configurable port/storage and Nginx Proxy Manager guidance. Do not deploy to remote ZimaOS in Phase 1.

AGPL-3.0-only original application code; separate third-party attribution/licensing. Never commit copyrighted assets without establishing redistribution permission. No synthetic test fixtures in production DB.

## Quality and required documentation

Maintain README.md, AGENTS.md, ROADMAP.md, CHANGELOG.md, CONTRIBUTING.md, SECURITY.md; docs/ARCHITECTURE.md, DATA_SOURCES.md, DATA_SCHEMA.md, MECHANICS_VERIFICATION.md, WIKI_INTEGRATION.md, DEPLOYMENT.md, DEVELOPMENT.md, TESTING.md, ASSET_LICENSING.md and HANDOFF.md.

Test adapter parsing, normalization, migrations, idempotency, duplicate detection, provenance/revisions, failure recovery, search, compatibility, API validation, rendering, Docker health and offline reads. Fixtures must be clearly labeled. Run relevant tests/builds/smokes and report actual results. Working vertical slices take priority over empty directories. Primary weapon and mod ingestion is the minimum if all categories are impractical.

At handoff report implemented features, structure/files, verified endpoints, Wiki capabilities/limitations, actual counts, tests/build/Docker results, bugs, unverified mechanics, security/licensing, exact launch commands and next phase. Update docs/HANDOFF.md cumulatively. Read shared memory per session instructions and save a concise substantial-task handoff; historical notes never override current live state or user instructions.
