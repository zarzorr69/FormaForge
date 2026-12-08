# Architecture

A single FastAPI process serves `/api` and the production Vite bundle. React handles navigation and keeps only theme/research notes on the device. SQLite resides in a persistent local directory. There is no external database, job broker, model server or paid dependency.

```text
Fixed source adapters → bounded policy-aware HTTP/cache
                      → per-provider validation and transaction
                      → raw revision history + normalized item snapshots
                      → SQLite WAL / FTS5 → API → React + browser cache
Executable knowledge → separate versioned rule registry (empty in v0.1.0)
```

Raw records are immutable by source/identity/content hash. Normalized items use UUIDv5 of upstream stable uniqueName; renaming does not change identity. Unknown fields remain in `extras`. Source transactions fail without modifying the prior dataset. Identical duplicates coalesce; conflicting duplicates reject the whole source. No cross-provider matching by display name is performed.

The scheduler checks every 30 seconds, starts immediately if no previous run exists, then uses a configurable six-hour interval from the last attempt. Exactly one job runs at a time; requests/downloads are serial. A Linux advisory process lock prevents the server and CLI from owning the same storage concurrently. Run one Uvicorn worker. Jobs persist source progress; an interrupted process is marked interrupted on restart. Restart resumes by rerunning sources idempotently, not continuing mid-record. Offline reads never depend on upstream success.

Sources are independent: WFCD primary/mod/arcane, Wiki, patchlogs, Public Export, official updates and drop tables. The last two are reference retrievals only. Public Export has bounded LZMA/index/manifest parsing but is policy-blocked in this environment. Wiki request/extraction contracts do not authorize actual crawling.

Future calculation modules implement `CalculationModule`; they receive structured context and return typed supported/unsupported results with sources/assumptions. No plugin implementation is loaded from database text. The empty registry deliberately produces no damage/DPS results. Optimization request/recommendation contracts distinguish goals, owned inventory, budgets, constraints and scenario conditions.

PWA service worker uses network-first caching of successful same-origin GETs, never writes/authorization responses or external images. It limits API cache entries indirectly through a 250-entry soft ceiling while preserving application assets. A cached status may be stale when disconnected; the UI labels offline mode. It does not proactively mirror the whole DB. Server-local offline reads cover all synchronized records even when the browser has not visited them.

The original CSS identity uses a muted dark green/lime palette, geometric CSS/SVG decoration and no proprietary interface assets. WFCD's documented linkable CDN supplies equipment images. Image caching is deliberately disabled pending a separate rights decision.
