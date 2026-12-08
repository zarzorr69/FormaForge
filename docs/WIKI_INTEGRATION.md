# Official Warframe Wiki integration

The Wiki is a mandatory primary knowledge source. **Live content integration is blocked, not complete.**

## Observed 2026-12-08

The initial investigation retrieved `https://wiki.warframe.com/robots.txt` (200) and one `api.php?action=query&meta=siteinfo&siprop=general%7Cextensions%7Crightsinfo&format=json` response (200). That one capability request was issued before the probe interpreted the downloaded robots file; it must not be used as authorization for further crawling. Subsequent application requests stop at the policy gate, and the revised investigation script uses that gate.

The response identified MediaWiki 1.45.8, article path `/w/$1`, API at `/api.php`, Bucket and Scribunto extensions, and **CC BY-NC-SA 3.0** in rightsinfo. Cargo was absent from the returned extension list. This does not prove all Bucket interfaces or data modules are public/stable. No Cargo endpoint or schema is invented.

Robots has `User-Agent: *` / `Disallow: /*api.php`, plus restrictions on Bucket/Special/action/revision URLs and named AI crawlers. The application identifies itself honestly as FormaForge and obeys the wildcard API block. No alternate user-agent, proxy, mirror, cookies, challenge bypass or HTML route is used to evade that restriction. Request permission or a supported export from the operator before changing access behavior.

## Implemented contracts, not live content claims

`WikiAdapter` has bounded requests for siteinfo, allpages discovery, recentchanges since timestamp with continuation, redirect-aware revision/slot retrieval, page image names and imageinfo/extmetadata. All pass through the same policy gate. `extract_wikitext` parses templates/parameters and named sections with mwparserfromhell; it leaves nested Lua invocations inert. Tests use synthetic wikitext and mocked policies, not downloaded equipment pages.

Infobox values, rank statistics, traits, abilities/scaling, arcane activation, interactions, exceptions, bugs and patch history can be preserved as inert template/section text, but their actual live schema has **not** been validated. Lua-backed values are unresolved. Request contracts alone do not implement resumable Wiki ingestion; no page cursors are persisted and no Wiki pages are imported in this release.

HTTP provides serial one-second pacing, 30-second timeouts, three bounded attempts with exponential delay, Retry-After support for numeric delays, ETag/Last-Modified conditionals, persistent cache and six-hour application scheduling. Server maxlag is requested. Provider-specific limits/policy beyond robots remain unverified; local pacing is our limit, not a claim of operator approval.

## Next implementation gate

Establish permitted access and clarify licensing/noncommercial reuse with operators. Verify real templates/modules/Bucket schemas and rights per file. Then implement durable discovery/change cursors, page-level raw revisions, title/redirect relationships, typed extraction with field-level provenance, independent tests and attribution. Do not cache images based only on their presence in a page; verify individual file rights. Preserve old data on any blocked or failed update.
