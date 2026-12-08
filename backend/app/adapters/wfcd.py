import json
from urllib.parse import quote
from app.schemas import Normalized, ModDetails, Compatibility
from app.adapters.http import SourceUnavailable

BASE = "https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/"
CATEGORIES = ("Primary", "Mods", "Arcanes")
STAT_KEYS = (
    "damage",
    "totalDamage",
    "criticalChance",
    "criticalMultiplier",
    "procChance",
    "fireRate",
    "magazineSize",
    "reloadTime",
    "multishot",
    "masteryReq",
    "accuracy",
    "noise",
    "trigger",
    "polarities",
    "exilusPolarity",
    "levelStats",
)


def normalize(raw: dict, category: str) -> Normalized:
    mod = None
    if category == "Mods":
        mod = ModDetails(
            max_rank=raw.get("fusionLimit"),
            base_drain=raw.get("baseDrain"),
            polarity=raw.get("polarity"),
            rarity=raw.get("rarity"),
            ranks=raw.get("levelStats", []),
            compatibility=Compatibility(
                equipment_types=[raw["compatName"]] if raw.get("compatName") else [],
                evidence=["WFCD compatName; not a resolved equipment restriction"],
            ),
            categories=[raw.get("type", "Mod")]
            + (["Augment"] if raw.get("isAugment") else []),
            acquisition=raw.get("drops", []),
        )
    image = raw.get("imageName")
    return Normalized(
        source_key=raw["uniqueName"],
        name=raw["name"],
        category=category,
        description=raw.get("description", ""),
        stats={k: raw[k] for k in STAT_KEYS if k in raw},
        attacks=raw.get("attacks", []),
        mod=mod,
        artwork={
            "url": "https://cdn.warframestat.us/img/" + quote(image, safe="")
            if image and image != "missing.png"
            else None,
            "credit": "Digital Extremes; linked via WFCD CDN",
            "cache_permitted": False,
        },
        patch_history=raw.get("patchlogs", []),
        extras=raw,
    )


async def fetch_items(fetcher, category):
    url = BASE + category + ".json"
    body, meta = await fetcher.get(url)
    try:
        records = json.loads(body)
    except ValueError:
        raise SourceUnavailable("Provider returned invalid JSON.") from None
    if not isinstance(records, list) or not records:
        raise SourceUnavailable("Provider returned an empty or unsupported dataset.")
    return records, url, meta
