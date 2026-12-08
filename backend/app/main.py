from contextlib import asynccontextmanager
import asyncio
import hmac
import re
from urllib.parse import urlsplit
from fastapi import FastAPI, HTTPException, Query, Request, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, func, text
from app.config import settings
from app.db import Session, migrate
from app.models import Item, RawRecord, SourceState, SyncRun, Setting
from app.sync import manager, SOURCES
from app.process_lock import writer_process
from app.engine import DOMAINS, OBJECTIVES, CalculationResult


@asynccontextmanager
async def lifespan(app):
    with writer_process():
        migrate()
        manager.initialize()
        manager.scheduler = asyncio.create_task(manager.schedule())
        yield
        await manager.stop()


app = FastAPI(title="FormaForge", version="0.1.0", lifespan=lifespan)


def row(value):
    return {c.name: getattr(value, c.name) for c in value.__table__.columns}


def authorize(request: Request):
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).netloc != request.headers.get("host"):
        raise HTTPException(403, "Cross-origin writes are not permitted.")
    if settings.admin_token and not hmac.compare_digest(
        request.headers.get("authorization", ""), "Bearer " + settings.admin_token
    ):
        raise HTTPException(401, "Administrator token required.")


@app.get("/api/health")
def health():
    with Session() as session:
        session.execute(text("SELECT count(*) FROM alembic_version")).scalar_one()
    return {"status": "ok", "version": "0.1.0"}


@app.get("/api/items")
def items(
    q: str = Query("", max_length=120),
    category: str | None = Query(None, max_length=80),
    limit: int = Query(36, ge=1, le=100),
    offset: int = Query(0, ge=0, le=100000),
):
    with Session() as session:
        stmt = select(Item)
        if category:
            stmt = stmt.where(Item.category == category)
        tokens = re.findall(r"\w+", q, flags=re.UNICODE)
        if tokens:
            query = " AND ".join('"' + t + '"*' for t in tokens)
            stmt = stmt.where(
                text(
                    "items.rowid IN (SELECT rowid FROM items_fts WHERE items_fts MATCH :search)"
                )
            ).params(search=query)
        total = session.scalar(select(func.count()).select_from(stmt.subquery()))
        records = session.scalars(
            stmt.order_by(Item.name, Item.id).limit(limit).offset(offset)
        ).all()
        return {
            "total": total,
            "items": [row(v) for v in records],
            "offset": offset,
            "limit": limit,
        }


@app.get("/api/items/{item_id}")
def item(item_id: str):
    with Session() as session:
        value = session.get(Item, item_id)
        if not value:
            raise HTTPException(404, "Equipment not found.")
        refs = session.scalars(
            select(RawRecord)
            .where(RawRecord.source_key == value.source_key)
            .order_by(RawRecord.id.desc())
        ).all()
        return {
            **row(value),
            "sources": [
                {k: v for k, v in row(r).items() if k != "payload"} for r in refs
            ],
        }


@app.get("/api/status")
def status():
    with Session() as session:
        counts = dict(
            session.execute(
                select(Item.category, func.count()).group_by(Item.category)
            ).all()
        )
        latest = session.scalar(select(SyncRun).order_by(SyncRun.id.desc()).limit(1))
        successful = session.scalar(
            select(SyncRun)
            .where(SyncRun.status == "success")
            .order_by(SyncRun.id.desc())
            .limit(1)
        )
        patch = session.get(SourceState, "patchlogs")
        return {
            "counts": counts,
            "sources": [
                row(s)
                for s in session.scalars(select(SourceState).order_by(SourceState.id))
            ],
            "run": row(latest) if latest else None,
            "last_success": successful.finished_at if successful else None,
            "total_sources": len(SOURCES),
            "database_bytes": sum(
                p.stat().st_size for p in settings.data_dir.glob("formaforge.db*")
            ),
            "cached_images": 0,
            "failed_records": None,
            "conflicting_records": None,
            "game_version": patch.details.get("latest") if patch else None,
            "interval_hours": manager.interval(),
            "auto_sync": settings.auto_sync,
            "admin_token_required": bool(settings.admin_token),
        }


@app.post("/api/sync", status_code=202, dependencies=[Depends(authorize)])
async def sync():
    if not manager.start():
        raise HTTPException(409, "Synchronization already running.")
    return {"status": "started"}


class Interval(BaseModel):
    hours: int = Field(ge=1, le=168)


@app.put("/api/settings/sync", dependencies=[Depends(authorize)])
def interval(value: Interval):
    with Session.begin() as session:
        setting = session.get(Setting, "sync_interval_hours")
        if not setting:
            setting = Setting(key="sync_interval_hours")
            session.add(setting)
        setting.value = {"hours": value.hours}
    return value


@app.get("/api/patches")
def patch_history(limit: int = Query(20, ge=1, le=100)):
    with Session() as session:
        # One current revision per source identity; ISO dates supplied by provider.
        records = session.scalars(
            select(RawRecord)
            .where(RawRecord.source == "patchlogs")
            .order_by(RawRecord.id.desc())
        ).all()
        seen = set()
        current = []
        for record in records:
            if record.source_key not in seen:
                current.append(record.payload)
                seen.add(record.source_key)
        return sorted(current, key=lambda r: str(r.get("date", "")), reverse=True)[
            :limit
        ]


@app.get("/api/mechanics")
def mechanics():
    return {
        "domains": DOMAINS,
        "objectives": OBJECTIVES,
        "rules": [],
        "result": CalculationResult().model_dump(),
    }


if settings.static_dir.is_dir():
    app.mount(
        "/assets", StaticFiles(directory=settings.static_dir / "assets"), name="assets"
    )

    @app.get("/{path:path}")
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "API route not found.")
        base = settings.static_dir.resolve()
        target = (base / path).resolve()
        if target.is_relative_to(base) and target.is_file():
            return FileResponse(target)
        return FileResponse(base / "index.html")
