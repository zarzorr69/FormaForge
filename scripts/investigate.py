"""Policy-gated, read-only source investigation. Run with backend dependencies.
From backend: uv run python ../scripts/investigate.py
Does not crawl a blocked endpoint, follow unapproved mirrors or import records.
"""
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app.adapters.http import Fetcher, SourceUnavailable
from app.adapters.wfcd import BASE, CATEGORIES
from app.adapters.references import PATCH_URL
from app.adapters.wiki import API

async def main():
    fetcher = Fetcher()
    urls = [BASE+c+'.json' for c in CATEGORIES] + [PATCH_URL, API+'?action=query&meta=siteinfo&format=json', 'https://www.warframe.com/updates', 'https://www.warframe.com/droptables', 'https://origin.warframe.com/PublicExport/index_en.txt.lzma']
    results=[]
    try:
        for url in urls:
            result={'url':url, 'checked_at':datetime.now(timezone.utc).isoformat()}
            try:
                body, meta = await fetcher.get(url)
                result.update(status='retrieved', bytes=len(body), revision=meta.get('revision'))
            except SourceUnavailable as exc:
                result.update(status='unavailable',reason=str(exc))
            results.append(result)
            print(json.dumps(result),flush=True)
    finally:
        await fetcher.close()
    output=Path(__file__).resolve().parents[1]/'docs'/'source-probe-latest.json'
    output.write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__': asyncio.run(main())
