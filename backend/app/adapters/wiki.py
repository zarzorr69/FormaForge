"""MediaWiki contracts. Requests always respect live robots policy.
No Lua evaluation, template expansion or executable formulas.
"""

from urllib.parse import urlencode
import json
import mwparserfromhell
from app.adapters.http import SourceUnavailable

API = "https://wiki.warframe.com/api.php"


def extract_wikitext(text):
    code = mwparserfromhell.parse(text)
    return {
        "templates": [
            {
                "name": str(t.name).strip(),
                "parameters": {
                    str(p.name).strip(): str(p.value).strip() for p in t.params
                },
            }
            for t in code.filter_templates()
        ],
        "sections": [
            {
                "heading": str(s.filter_headings()[0].title).strip()
                if s.filter_headings()
                else "Introduction",
                "text": str(s),
            }
            for s in code.get_sections()
        ],
        "verification": "Documented",
        "extraction": "Uninterpreted template parameters and sections; Lua-backed values unresolved",
    }


class WikiAdapter:
    def __init__(self, fetcher):
        self.fetcher = fetcher

    async def query(self, **params):
        url = (
            API
            + "?"
            + urlencode(
                {
                    "action": "query",
                    "format": "json",
                    "formatversion": 2,
                    "maxlag": 5,
                    **params,
                }
            )
        )
        body, meta = await self.fetcher.get(url)
        data = json.loads(body)
        if "error" in data:
            raise SourceUnavailable("Wiki API reported an error; retained local data.")
        return data, meta

    async def capabilities(self):
        return await self.query(meta="siteinfo", siprop="general|extensions|rightsinfo")

    async def discover(self, cursor=""):
        return await self.query(
            list="allpages",
            apnamespace=0,
            aplimit=50,
            **({"apcontinue": cursor} if cursor else {}),
        )

    async def changes(self, since, cursor=""):
        return await self.query(
            list="recentchanges",
            rcstart=since,
            rcdir="newer",
            rcprop="title|ids|timestamp",
            rclimit=50,
            **({"rccontinue": cursor} if cursor else {}),
        )

    async def pages(self, titles):
        return await self.query(
            titles="|".join(titles[:20]),
            redirects=1,
            prop="revisions|pageimages",
            rvprop="ids|timestamp|content",
            rvslots="main",
            piprop="name",
        )

    async def image_info(self, title):
        return await self.query(
            titles=title, prop="imageinfo", iiprop="url|extmetadata"
        )
