# Data sources and retrieval evidence

Investigated 2026-12-08. `source-probe.json` records initial URL/status/byte/checksum evidence, not ongoing availability or permission. The application subsequently applies a conservative robots gate to every source and redirect. Initial probe retrieval and policy-approved application ingestion are distinguished below.

| Source / verified URL | Retrieval/schema | Application result |
|---|---|---|
| `https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/Primary.json` | 200; array, stable uniqueName, name, attacks and stats | 197 imported |
| same directory `Mods.json` | 200; array, fusionLimit, levelStats, compatName | 1,809 imported |
| same directory `Arcanes.json` | 200; array with rank text, type and drops | 172 imported |
| `https://raw.githubusercontent.com/WFCD/warframe-patchlogs/master/data/patchlogs.json` | 200 during application sync; array with name/date/url/changes/fixes/additions | 914 raw patch records |
| `https://wiki.warframe.com/robots.txt` | 200; wildcard API disallow | Wiki content blocked |
| `https://wiki.warframe.com/api.php?...siteinfo...` | Initial capability probe 200; MediaWiki/Bucket, CC BY-NC-SA 3.0 | No further API calls under current policy |
| `https://www.warframe.com/updates` | 200, redirects to `/en/patch-notes`; HTML | Cached reference only; no invented JSON API |
| `https://www.warframe.com/droptables` | Initial 200 redirect to official DigitalOcean Spaces HTML asset | Application blocked because redirected origin robots could not be established |
| `https://origin.warframe.com/PublicExport/index_en.txt.lzma` | Initial 200; LZMA index with hashed manifest names | Application blocked because origin robots could not be established |
| `https://content.warframe.com/PublicExport/Manifest/<index-provided-name>` | URL construction documented by Public Export reference; bounded parser exists | Manifest retrieval not verified by this application run |

Public Export reference: https://wiki.warframe.com/w/Public_Export. The index is decoded with bounded LZMA memory/output; manifest names must match expected patterns. Never hardcode an example hash or pretend an index response proves manifest data integration.

WFCD upstream README, package metadata and MIT license were retrieved. README documents the linkable image CDN. Patch endpoint was discovered in upstream index.js, not guessed. Full dropped/official HTML schemas are not normalized. The latest patch known to the retrieved dataset was **Iceblade of Narin: The Icebind: Hotfix 44.1.4**, dated **2026-10-27T19:05:16Z**. This is a provider observation, not independent proof of the current live game version.

## Retrieval behavior

Fixed HTTPS URLs; serial concurrency of one; one-second minimum pacing; 30-second timeout; 20 MB response limit; up to three attempts on transient statuses/network failure, exponential backoff and bounded numeric Retry-After. Provider 403/access restrictions are never retried as evasion. Conditional ETag/Last-Modified requests and atomic cache-file replacement persist across restarts. Policy failure retains previously imported data. A 404 robots response is treated as no rules; other unavailable-policy failures fail closed. Wildcards and longest-match Allow/Disallow are supported and tested.

No authenticated GitHub API quota is consumed: raw files use the documented repository content URLs. Published provider-specific quotas, commercial data rights and image cache permissions are not fully established. Local bounds do not imply an upstream SLA or permission. See WIKI_INTEGRATION.md and ASSET_LICENSING.md.

WFCD snapshots may combine sources and conventions. Top-level criticalChance is fractional while attack crit_chance may be percentage-valued. Preserve units and raw fields; do not calculate with them until normalized and validated. An unavailable source never substitutes synthetic records.
