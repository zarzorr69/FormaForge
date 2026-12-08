# Code, data and asset licensing

- Original FormaForge code: **AGPL-3.0-only**, LICENSE. This covers original CSS, geometric icon and application source, not third-party content.
- WFCD warframe-items and warframe-patchlogs repositories declare MIT. See THIRD_PARTY_NOTICES.md and upstream licenses. This covers their contributions; it does not establish ownership of all game text, images or Wiki-derived fields embedded in a dataset.
- Warframe, equipment names, game assets and underlying game material belong to Digital Extremes and relevant rightsholders. Public endpoint availability is not a blanket redistribution license.
- Official Wiki siteinfo reports CC BY-NC-SA 3.0. That is separate from AGPL and has noncommercial/share-alike conditions. Images can have different rights. No Wiki page-content crawl or image bundle ships here.

The repository and Docker image contain no downloaded game data/artwork. Runtime data is stored in ignored persistent storage. Raw records preserve source URLs, timestamps and revision hashes. Attribution is shown on detail pages. WFCD README explicitly documents its `https://cdn.warframestat.us/img/${item.imageName}` service as a linkable image resource. The UI uses those source-provided image names, credits Digital Extremes/WFCD and falls back to an explicit neutral placeholder. No generated replacement equipment art is used.

**Cached image count is zero by design.** The service worker excludes cross-origin images and the backend does not download them. Persistent redistribution/caching rights have not been established sufficiently for a bundled asset cache. Browser HTTP caching controlled by the CDN is distinct from distributing an application-owned image bundle. Public Export, drop tables and Wiki content need their own review before repackaging or commercial use.

Do not redistribute the local database, browser screenshots containing equipment art, or backups as AGPL-only content. Source-code screenshots for review are runtime artifacts, excluded from Git. Operators are responsible for their deployment's permitted use; no blanket legal conclusion is asserted.
