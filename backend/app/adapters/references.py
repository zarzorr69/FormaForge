"""Independent reference adapters; do not overwrite equipment statistics."""

import json
import lzma
import re
from urllib.parse import quote
from app.adapters.http import SourceUnavailable

PATCH_URL = "https://raw.githubusercontent.com/WFCD/warframe-patchlogs/master/data/patchlogs.json"


async def patches(fetcher):
    body, meta = await fetcher.get(PATCH_URL)
    data = json.loads(body)
    if not isinstance(data, list) or not data:
        raise SourceUnavailable("Unsupported patch log schema.")
    return {"records": data, "revision": meta["revision"], "url": PATCH_URL}


async def public_export(fetcher):
    url = "https://origin.warframe.com/PublicExport/index_en.txt.lzma"
    body, meta = await fetcher.get(url)
    # Game indexes can have trailing bytes; a single bounded stream is intentional.
    decompressor = lzma.LZMADecompressor(memlimit=64 * 1024 * 1024)
    decoded = decompressor.decompress(body, max_length=1_000_000).decode()
    if not decompressor.eof:
        raise SourceUnavailable("Public Export index exceeds limit or is truncated.")
    names = decoded.splitlines()
    weapon = next(
        (
            n
            for n in names
            if re.fullmatch(r"ExportWeapons_en\.json![A-Za-z0-9_+\-]+", n)
        ),
        None,
    )
    if not weapon:
        raise SourceUnavailable("Weapons manifest not present in index.")
    manifest_url = "https://content.warframe.com/PublicExport/Manifest/" + quote(
        weapon, safe="!_+-"
    )
    data, manifest_meta = await fetcher.get(manifest_url)
    records = json.loads(data, strict=False)
    if not isinstance(records.get("ExportWeapons"), list):
        raise SourceUnavailable("Unsupported Public Export schema.")
    return {
        "index": names,
        "manifest": records,
        "revision": manifest_meta["revision"],
        "url": manifest_url,
    }


async def official_page(fetcher, url):
    body, meta = await fetcher.get(url)
    return {
        "url": url,
        "revision": meta["revision"],
        "bytes": len(body),
        "format": "HTML reference; not normalized",
    }
