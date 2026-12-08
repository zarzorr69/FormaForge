import asyncio
import hashlib
import json
import logging
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid5
from sqlalchemy import select, update
from app.config import settings
from app.db import Session
from app.models import Item, RawRecord, SourceState, SyncRun, Setting, now
from app.adapters.http import Fetcher, SourceUnavailable, PolicyBlocked
from app.adapters.wfcd import CATEGORIES, normalize, fetch_items
from app.adapters.wiki import WikiAdapter
from app.adapters.references import patches, public_export, official_page

log = logging.getLogger(__name__)
SOURCES = [
    "wfcd-primary",
    "wfcd-mods",
    "wfcd-arcanes",
    "wiki",
    "patchlogs",
    "public-export",
    "official-updates",
    "official-drops",
]
LICENSE = "WFCD MIT compilation; underlying Digital Extremes assets and Wiki contributions retain their rights"


def digest(payload):
    return hashlib.sha256(
        json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    ).hexdigest()


def ingest(session, source, category, records, url):
    """Validate entire source before writing; caller owns transaction."""
    parsed = []
    seen = {}
    for raw in records:
        item = normalize(raw, category)
        if item.source_key in seen:
            if seen[item.source_key] != raw:
                raise SourceUnavailable(
                    "Conflicting duplicate identifiers; source transaction rolled back."
                )
            continue
        seen[item.source_key] = raw
        parsed.append((item, raw))
    changed = 0
    for item, raw in parsed:
        revision = digest(raw)
        existing = session.scalar(
            select(RawRecord).where(
                RawRecord.source == source,
                RawRecord.source_key == item.source_key,
                RawRecord.revision == revision,
            )
        )
        if not existing:
            session.add(
                RawRecord(
                    source=source,
                    source_key=item.source_key,
                    revision=revision,
                    url=url,
                    payload=raw,
                    license=LICENSE,
                )
            )
        id = str(uuid5(NAMESPACE_URL, item.source_key))
        current = session.get(Item, id)
        structured = item.model_dump()
        if current and current.structured == structured:
            continue
        if current is None:
            current = Item(id=id, source_key=item.source_key)
            session.add(current)
        current.name = item.name
        current.category = category
        current.description = item.description
        current.structured = structured
        current.updated_at = now()
        current.verification = "Documented"
        changed += 1
    return changed


def import_items(source, category, records, url, run_id):
    with Session.begin() as session:
        changed = ingest(session, source, category, records, url)
        session.get(SyncRun, run_id).changed += changed


def import_patches(source, result):
    with Session.begin() as session:
        for record in result["records"]:
            key = record.get("url") or record.get("name")
            if not key:
                raise SourceUnavailable("Patch record lacks identity.")
            rev = digest(record)
            if not session.scalar(
                select(RawRecord.id).where(
                    RawRecord.source == source,
                    RawRecord.source_key == key,
                    RawRecord.revision == rev,
                )
            ):
                session.add(
                    RawRecord(
                        source=source,
                        source_key=key,
                        revision=rev,
                        url=result["url"],
                        payload=record,
                        license=LICENSE,
                    )
                )


async def commit_worker(function, *args):
    """One awaited import worker; finish an atomic transaction before shutdown."""
    task = asyncio.create_task(asyncio.to_thread(function, *args))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        await task
        raise


class SyncManager:
    def __init__(self):
        self.task = None
        self.scheduler = None
        self.lock = asyncio.Lock()

    def initialize(self):
        with Session.begin() as session:
            for source in SOURCES:
                if session.get(SourceState, source) is None:
                    session.add(SourceState(id=source))
            session.execute(
                update(SyncRun)
                .where(SyncRun.status == "running")
                .values(status="interrupted", finished_at=now())
            )
            session.execute(
                update(SourceState)
                .where(SourceState.status == "running")
                .values(status="interrupted", message="Interrupted; safe to retry.")
            )

    def interval(self):
        with Session() as session:
            value = session.get(Setting, "sync_interval_hours")
            return value.value["hours"] if value else settings.sync_interval_hours

    def start(self):
        if self.task and not self.task.done():
            return False
        self.task = asyncio.create_task(self.run())
        return True

    async def schedule(self):
        while True:
            if settings.auto_sync:
                with Session() as session:
                    latest = session.scalar(
                        select(SyncRun).order_by(SyncRun.id.desc()).limit(1)
                    )
                    due = (
                        not latest
                        or (
                            datetime.now(timezone.utc)
                            - datetime.fromisoformat(latest.started_at)
                        ).total_seconds()
                        >= self.interval() * 3600
                    )
                if due:
                    self.start()
            await asyncio.sleep(30)

    async def stop(self):
        for task in (self.scheduler, self.task):
            if task and not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

    async def run(self):
        async with self.lock:
            with Session.begin() as session:
                run = SyncRun()
                session.add(run)
                session.flush()
                run_id = run.id
            fetcher = Fetcher()
            try:
                for index, source in enumerate(SOURCES):
                    with Session.begin() as session:
                        state = session.get(SourceState, source)
                        state.status = "running"
                        state.last_attempt = now()
                        state.message = "Retrieving source"
                    try:
                        if source.startswith("wfcd-"):
                            category = CATEGORIES[index]
                            records, url, meta = await fetch_items(fetcher, category)
                            await commit_worker(
                                import_items, source, category, records, url, run_id
                            )
                            details = {
                                "records": len(records),
                                "revision": meta["revision"],
                                "url": url,
                            }
                        elif source == "wiki":
                            data, meta = await WikiAdapter(fetcher).capabilities()
                            details = {
                                "capabilities": data,
                                "revision": meta["revision"],
                                "content_sync": "Capability probe only; extraction requires approved provider policy and schema validation.",
                            }
                        elif source == "patchlogs":
                            result = await patches(fetcher)
                            await commit_worker(import_patches, source, result)
                            latest = max(
                                result["records"], key=lambda r: str(r.get("date", ""))
                            )
                            details = {
                                "records": len(result["records"]),
                                "latest": {
                                    k: latest.get(k) for k in ["name", "date", "url"]
                                },
                                "revision": result["revision"],
                            }
                        elif source == "public-export":
                            result = await public_export(fetcher)
                            with Session.begin() as session:
                                if not session.scalar(
                                    select(RawRecord.id).where(
                                        RawRecord.source == source,
                                        RawRecord.revision == result["revision"],
                                    )
                                ):
                                    session.add(
                                        RawRecord(
                                            source=source,
                                            source_key="ExportWeapons_en",
                                            revision=result["revision"],
                                            url=result["url"],
                                            payload=result["manifest"],
                                            license="Digital Extremes; informational use, no blanket redistribution grant verified",
                                        )
                                    )
                            details = {
                                "records": len(result["manifest"]["ExportWeapons"]),
                                "revision": result["revision"],
                                "url": result["url"],
                                "role": "Raw reference; no automatic cross-provider merge",
                            }
                        else:
                            details = await official_page(
                                fetcher,
                                "https://www.warframe.com/"
                                + (
                                    "updates"
                                    if source == "official-updates"
                                    else "droptables"
                                ),
                            )
                        with Session.begin() as session:
                            state = session.get(SourceState, source)
                            state.status = "healthy"
                            state.message = "Synchronization completed"
                            state.last_success = now()
                            state.details = details
                    except Exception as exc:
                        log.warning("Source %s failed: %s", source, type(exc).__name__)
                        with Session.begin() as session:
                            state = session.get(SourceState, source)
                            state.status = (
                                "blocked" if isinstance(exc, PolicyBlocked) else "error"
                            )
                            state.message = (
                                str(exc)
                                if isinstance(exc, SourceUnavailable)
                                else "Source data could not be validated; retained last valid data."
                            )
                            run = session.get(SyncRun, run_id)
                            run.failed += 1
                            if "Conflicting duplicate" in state.message:
                                run.conflicts += 1
                    with Session.begin() as session:
                        session.get(SyncRun, run_id).progress = index + 1
                with Session.begin() as session:
                    run = session.get(SyncRun, run_id)
                    run.status = "partial" if run.failed else "success"
                    run.finished_at = now()
            except asyncio.CancelledError:
                with Session.begin() as session:
                    run = session.get(SyncRun, run_id)
                    run.status = "interrupted"
                    run.finished_at = now()
                    session.execute(
                        update(SourceState)
                        .where(SourceState.status == "running")
                        .values(
                            status="interrupted",
                            message="Shutdown interrupted this source; safe to retry.",
                        )
                    )
                raise
            finally:
                await fetcher.close()


manager = SyncManager()
