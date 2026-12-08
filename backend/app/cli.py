import argparse
import asyncio
import sqlite3
from pathlib import Path
from app.config import settings
from app.db import migrate
from app.sync import manager
from app.process_lock import writer_process


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["sync", "backup"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "sync":
        with writer_process():
            migrate()
            manager.initialize()
            asyncio.run(manager.run())
    else:
        if not args.output:
            parser.error("--output is required for backup")
        if args.output.exists():
            parser.error("Backup destination already exists")
        source_path = (settings.data_dir / "formaforge.db").resolve()
        if not source_path.is_file():
            parser.error("No existing database to back up")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with (
            sqlite3.connect(source_path.as_uri() + "?mode=ro", uri=True) as source,
            sqlite3.connect(args.output) as dest,
        ):
            source.backup(dest)
        print(f"Backup written to {args.output}")


if __name__ == "__main__":
    main()
