import sqlite3
import pytest
import httpx
from fastapi.testclient import TestClient
from sqlalchemy import select, func, text
from app.db import Session, engine, migrate
from app.models import Item, RawRecord, SourceState, SyncRun
from app.sync import ingest, SyncManager, SOURCES
from app.adapters.wfcd import normalize, fetch_items
from app.adapters.wiki import extract_wikitext, WikiAdapter
from app.adapters.http import Fetcher, PolicyBlocked, SourceUnavailable, robots_allowed
from app.schemas import ModDetails
from app.main import app
from app.config import settings


def test_migration_wal_and_fts():
    migrate()
    with engine.connect() as c:
        assert c.execute(text("PRAGMA journal_mode")).scalar() == "wal"
        assert (
            c.execute(text("SELECT version_num FROM alembic_version")).scalar()
            == "0001"
        )
        assert c.execute(text("SELECT count(*) FROM items_fts")).scalar() == 0


def test_normalization_unknown_fields_and_attacks(weapon):
    item = normalize(weapon, "Primary")
    assert item.extras["futureField"] == {"preserved": True}
    assert item.attacks == weapon["attacks"]
    assert item.stats["criticalChance"] == 0.2


def test_idempotency_identity_duplicates_provenance_revisions(weapon):
    with Session.begin() as s:
        assert (
            ingest(
                s, "fixture", "Primary", [weapon, weapon], "https://example.test/source"
            )
            == 1
        )
    with Session.begin() as s:
        assert (
            ingest(s, "fixture", "Primary", [weapon], "https://example.test/source")
            == 0
        )
        item = s.scalar(select(Item))
        original_id = item.id
        assert item.verification == "Documented"
        record = s.scalar(select(RawRecord))
        assert record.url == "https://example.test/source"
        assert record.retrieved_at
        assert len(record.revision) == 64
    newer = {**weapon, "name": "Renamed Fixture"}
    with Session.begin() as s:
        assert (
            ingest(s, "fixture", "Primary", [newer], "https://example.test/source") == 1
        )
    with Session() as s:
        assert s.scalar(select(func.count()).select_from(Item)) == 1
        assert s.scalar(select(func.count()).select_from(RawRecord)) == 2
        assert s.scalar(select(Item)).id == original_id


def test_duplicate_conflict_rolls_back(weapon):
    with pytest.raises(SourceUnavailable), Session.begin() as s:
        ingest(
            s,
            "fixture",
            "Primary",
            [weapon, {**weapon, "name": "Conflicting fixture"}],
            "https://example.test",
        )
    with Session() as s:
        assert s.scalar(select(func.count()).select_from(Item)) == 0


def test_failed_import_retains_prior_dataset(weapon):
    with Session.begin() as s:
        ingest(s, "fixture", "Primary", [weapon], "https://example.test")
    with pytest.raises((KeyError, ValueError)), Session.begin() as s:
        ingest(
            s,
            "fixture",
            "Primary",
            [{**weapon, "name": "Uncommitted"}, {}],
            "https://example.test",
        )
    with Session() as s:
        assert s.scalar(select(Item)).name == weapon["name"]


def test_mod_compatibility_rank_schema():
    raw = {
        "uniqueName": "/Fixture/Mod",
        "name": "Fixture Mod",
        "fusionLimit": 3,
        "baseDrain": 4,
        "compatName": "Rifle",
        "levelStats": [{"stats": ["Synthetic +5%"]}],
        "polarity": "madurai",
        "isAugment": True,
    }
    mod = normalize(raw, "Mods").mod
    assert mod.max_rank == 3 and mod.ranks[0]["stats"] == ["Synthetic +5%"]
    assert (
        mod.compatibility.equipment_types == ["Rifle"]
        and not mod.compatibility.resolved
    )
    assert "Augment" in mod.categories
    with pytest.raises(ValueError):
        ModDetails(max_rank=-1)


def test_api_search_details_validation_and_offline(weapon):
    with TestClient(app) as client:
        with Session.begin() as s:
            ingest(s, "fixture", "Primary", [weapon], "https://example.test/source")
        data = client.get("/api/items", params={"q": "Blast"}).json()
        assert data["total"] == 1
        assert (
            client.get("/api/items", params={"category": "Mods"}).json()["total"] == 0
        )
        assert client.get("/api/items", params={"q": '" OR * --'}).status_code == 200
        detail = client.get("/api/items/" + data["items"][0]["id"]).json()
        assert detail["sources"][0]["source"] == "fixture"
        assert client.get("/api/items/missing").status_code == 404
        assert client.get("/api/items?limit=1000").status_code == 422
        assert client.put("/api/settings/sync", json={"hours": 0}).status_code == 422
        assert client.get("/api/health").json()["status"] == "ok"
        # No network calls needed to read synchronized data.
        assert client.get("/api/items").json()["total"] == 1
        assert client.get("/api/mechanics").json()["result"]["status"] == "unsupported"


def test_write_auth_and_origin(monkeypatch):
    monkeypatch.setattr(settings, "admin_token", "fixture-secret")
    with TestClient(app) as client:
        assert client.put("/api/settings/sync", json={"hours": 12}).status_code == 401
        headers = {"Authorization": "Bearer fixture-secret"}
        assert (
            client.put(
                "/api/settings/sync", json={"hours": 12}, headers=headers
            ).status_code
            == 200
        )
        assert client.get("/api/status").json()["interval_hours"] == 12
        assert (
            client.put(
                "/api/settings/sync",
                json={"hours": 12},
                headers={**headers, "Origin": "https://evil.test"},
            ).status_code
            == 403
        )
        assert "fixture-secret" not in client.get("/api/status").text


def test_restart_recovers_interrupted_job():
    with Session.begin() as s:
        s.add(SyncRun(status="running"))
    SyncManager().initialize()
    with Session() as s:
        assert s.scalar(select(SyncRun)).status == "interrupted"
        assert s.scalar(select(func.count()).select_from(SourceState)) == len(SOURCES)


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/api.php?action=query", False),
        ("/w/Test", True),
        ("/w/Special:Search", False),
        ("/allowed/x", True),
    ],
)
def test_robots_wildcards(path, expected):
    robots = "User-agent: *\nDisallow: /*api.php\nDisallow: /w/Special:\nDisallow: /allowed/\nAllow: /allowed/x"
    assert robots_allowed(robots, "https://wiki.example" + path) == expected


def test_robots_specific_group():
    assert not robots_allowed(
        "User-agent: *\nAllow: /\nUser-agent: FormaForge\nDisallow: /",
        "https://example.test/a",
    )


async def test_conditional_http_cache(tmp_path):
    requests = []

    def handler(request):
        requests.append(request)
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        if request.headers.get("if-none-match") == '"fixture"':
            return httpx.Response(304)
        return httpx.Response(
            200, json=[{"name": "Synthetic fixture"}], headers={"ETag": '"fixture"'}
        )

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    first, meta = await fetcher.get("https://example.test/data")
    second, _ = await fetcher.get("https://example.test/data")
    assert first == second and meta["etag"] == '"fixture"'
    assert requests[-1].headers["if-none-match"] == '"fixture"'
    await fetcher.close()


async def test_policy_block_prevents_wiki_request(tmp_path):
    paths = []

    def handler(request):
        paths.append(request.url.path)
        return httpx.Response(200, text="User-agent: *\nDisallow: /*api.php")

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    with pytest.raises(PolicyBlocked):
        await WikiAdapter(fetcher).capabilities()
    assert paths == ["/robots.txt"]
    await fetcher.close()


async def test_retry_bounded(tmp_path, monkeypatch):
    import app.adapters.http as module

    async def no_wait(_):
        pass

    monkeypatch.setattr(module.asyncio, "sleep", no_wait)
    hits = []

    def handler(request):
        hits.append(request.url.path)
        return httpx.Response(503)

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    with pytest.raises(SourceUnavailable):
        await fetcher.get("https://example.test/data", policy=False)
    assert len(hits) == 3
    await fetcher.close()


async def test_download_bound(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_download_bytes", 1000)
    fetcher = Fetcher(
        tmp_path,
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, content=b"x" * 1001)
        ),
    )
    with pytest.raises(SourceUnavailable):
        await fetcher.get("https://example.test/data", policy=False)
    await fetcher.close()


async def test_adapter_parsing(weapon, tmp_path):
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="")
        return httpx.Response(200, json=[weapon])

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    records, url, meta = await fetch_items(fetcher, "Primary")
    assert records == [weapon] and url.endswith("Primary.json") and meta["revision"]
    await fetcher.close()


def test_wiki_extraction_never_evaluates():
    fixture = "{{Weapon|damage=123|special={{#invoke:Fixture|run}}}}\n== Bugs ==\nSynthetic bug.\n== Patch History ==\nFixture change."
    value = extract_wikitext(fixture)
    assert value["verification"] == "Documented"
    assert value["templates"][0]["parameters"]["damage"] == "123"
    assert "#invoke" in value["templates"][0]["parameters"]["special"]
    assert any(s["heading"] == "Bugs" for s in value["sections"])


async def test_provider_failure_isolation_and_recovery(monkeypatch, weapon):
    import app.sync as sync

    async def fetch(fetcher, category):
        if category == "Mods":
            raise SourceUnavailable("Fixture outage")
        return (
            [{**weapon, "uniqueName": weapon["uniqueName"] + category}],
            "https://example.test",
            {"revision": "fixture"},
        )

    async def blocked(*args, **kwargs):
        raise PolicyBlocked("Fixture policy block")

    monkeypatch.setattr(sync, "fetch_items", fetch)
    monkeypatch.setattr(sync.WikiAdapter, "capabilities", blocked)
    monkeypatch.setattr(sync, "patches", blocked)
    monkeypatch.setattr(sync, "public_export", blocked)
    monkeypatch.setattr(sync, "official_page", blocked)
    manager = SyncManager()
    manager.initialize()
    await manager.run()
    with Session() as s:
        assert s.get(SourceState, "wfcd-primary").status == "healthy"
        assert s.get(SourceState, "wfcd-mods").status == "error"
        assert s.scalar(select(SyncRun)).status == "partial"
        assert s.scalar(select(func.count()).select_from(Item)) == 2
    await manager.run()
    with Session() as s:
        assert s.scalar(select(func.count()).select_from(Item)) == 2


def test_backup_snapshot(weapon, tmp_path):
    with Session.begin() as s:
        ingest(s, "fixture", "Primary", [weapon], "https://example.test")
    target = tmp_path / "backup.db"
    with (
        sqlite3.connect(settings.data_dir / "formaforge.db") as source,
        sqlite3.connect(target) as dest,
    ):
        source.backup(dest)
    with sqlite3.connect(target) as c:
        assert c.execute("select count(*) from items").fetchone()[0] == 1


async def test_robots_html_challenge_is_not_permission(tmp_path):
    fetcher = Fetcher(
        tmp_path,
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                200,
                text="<html>Challenge</html>",
                headers={"content-type": "text/html"},
            )
        ),
    )
    with pytest.raises(PolicyBlocked):
        await fetcher.get("https://example.test/data")
    await fetcher.close()


async def test_corrupt_cache_is_refetched(tmp_path):
    import hashlib

    url = "https://example.test/data"
    key = hashlib.sha256(url.encode()).hexdigest()
    (tmp_path / (key + ".json")).write_text("{broken")
    (tmp_path / (key + ".body")).write_bytes(b"broken")

    def handler(request):
        assert "if-none-match" not in request.headers
        return httpx.Response(200, content=b"repaired")

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    body, _ = await fetcher.get(url, policy=False)
    assert body == b"repaired"
    await fetcher.close()


async def test_public_export_manifest_parsing(tmp_path):
    import lzma
    from app.adapters.references import public_export

    # Explicit synthetic compressed manifest; not a real game endpoint/hash.
    def handler(request):
        if request.url.path.endswith("robots.txt"):
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        if request.url.path.endswith("lzma"):
            return httpx.Response(
                200, content=lzma.compress(b"ExportWeapons_en.json!00_fixture\r\n")
            )
        assert request.url.path.endswith("ExportWeapons_en.json!00_fixture")
        return httpx.Response(
            200,
            json={
                "ExportWeapons": [
                    {"uniqueName": "/Fixture/Export", "name": "Synthetic fixture"}
                ]
            },
        )

    fetcher = Fetcher(tmp_path, transport=httpx.MockTransport(handler))
    result = await public_export(fetcher)
    assert result["manifest"]["ExportWeapons"][0]["name"] == "Synthetic fixture"
    await fetcher.close()


def test_process_writer_lock_excludes_other_owner():
    from app.process_lock import writer_process

    with writer_process():
        with pytest.raises(RuntimeError), writer_process():
            pass
    with writer_process():
        pass


def test_migration_downgrade_and_upgrade():
    from alembic import command
    from alembic.config import Config

    cfg = Config("alembic.ini")
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    with engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM items_fts")).scalar() == 0
