"""Prevent multiple schedulers/writers across server and CLI processes on Linux."""

import fcntl
from contextlib import contextmanager
from app.config import settings


@contextmanager
def writer_process():
    with (settings.data_dir / "writer.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError(
                "FormaForge already owns this data directory. Use its /api/sync endpoint."
            ) from None
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
