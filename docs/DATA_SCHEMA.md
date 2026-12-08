# Data schema

Migration `0001` owns seven application tables and an FTS5 virtual table with insert/update/delete triggers. Alembic's version table records schema state.

| Table | Purpose |
|---|---|
| items | UUIDv5 stable ID, unique source key, name/category/description, normalized JSON, verification, update timestamp |
| raw_records | Source, key, revision hash, URL, retrieval timestamp, full raw JSON, license statement; unique source/key/revision |
| sources | Health, safe message, last attempt/success, source-specific metadata |
| sync_runs | Start/end/status, source progress, changed item count, failed/conflicting **source** counts |
| settings | Persisted sync interval; secrets remain environment-only |
| rules | Reserved versioned executable-rule specifications; empty registry |
| items_fts | Name/description full-text search with prefix matching |

`Normalized` and `ModDetails` define structured fields. Statistics retain provider keys/units, attacks remain independent objects, and complete unknown fields are preserved in extras. Mod ranks preserve descriptive text: no inference of formulas, drain progression or eligibility. `compatName` is an unresolved source label, not proof that a mod fits every equipment item of that label. Exclusions, conditions, stacks, duration and set bonuses have schema positions but are not inferred from prose.

Category strings are extensible. Phase 1 normalizes Primary, Mods and Arcanes only. Future categories include every system listed in AGENTS.md; slots and relationships must use stable IDs. Variants, Incarnon evolutions, forced procs and restrictions currently remain source data where provided, not a resolved ontology.

Revision = SHA-256 of canonical record JSON, distinct from a MediaWiki revision ID or Git commit. Collection ETags/checksums are stored in source/cache metadata. Returning to a prior raw revision does not duplicate history; item snapshots can still update. There is no automatic deletion when an item disappears upstream. No silent cross-source merging or fabricated conflict count: detected conflicts presently mean inconsistent duplicate identifiers within one source.

RuleSpec includes ID/version, applicable equipment/game versions, references, formula description or implementation ID, exceptions, verification and regression-test identifiers. Future rule activation must validate these fields and approved executable code separately from database storage.
