# Roadmap

## v0.1.0 — Foundation

Implemented: migrated local store, raw/structured separation, primary/mod/arcane ingestion, independent health, conditional HTTP cache, search, provenance, patch archive, responsive UI, PWA cache, Docker/resource configuration and test suites.

Restricted or incomplete: live Wiki content sync and Lua-backed data normalization; Public Export normalization; drop-table parsing; cached artwork permissions; complete category coverage; conflict reconciliation between providers. Core Wiki integration remains required and is **not** considered complete because an adapter contract exists.

## v0.2 — Knowledge correctness and Wiki access

1. Establish permitted Wiki access with the operator; validate Bucket/Lua/MediaWiki schemas without bypasses. Add cursor checkpoints, approved content licensing attribution and revision/diff UI.
2. Normalize rank effects, compatibility, variants, relationships and special attacks with explicit units and field-level provenance.
3. Reconcile Public Export/WFCD/Wiki differences; add deletion/tombstone and staleness policies. Implement retention and content-cache quotas.
4. Establish image caching rights; expand secondary/melee/Warframes and all remaining moddable categories incrementally.
5. Add saved server-side loadout configurations and truthful capacity/polarity validation.

## Later milestones

Validated rule registry and regression fixtures → damage scenarios/simulator → explainable constrained optimizer → shared-configuration Forma planner → full-loadout synergy and resource-sensitive optimization. No scheduled release date or unverified performance promise.
