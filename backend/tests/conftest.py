# ruff: noqa: E402
"""All test databases are temporary; all equipment fixtures are synthetic."""

import os
import tempfile

TEST_DIR = tempfile.TemporaryDirectory(prefix="formaforge-tests-")
os.environ["FF_DATA_DIR"] = TEST_DIR.name
os.environ["FF_AUTO_SYNC"] = "false"
os.environ["FF_REQUEST_DELAY"] = "0.25"
import pytest
from app.db import migrate, engine
from app.models import Base


@pytest.fixture(autouse=True)
def clean_db():
    migrate()
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    yield


@pytest.fixture
def weapon():
    return {
        "uniqueName": "/Fixture/Weapons/Test",
        "name": "Fixture Blaster",
        "description": "SYNTHETIC TEST FIXTURE ONLY",
        "category": "Primary",
        "criticalChance": 0.2,
        "attacks": [{"name": "Test mode", "damage": {"impact": 10}}],
        "futureField": {"preserved": True},
    }
