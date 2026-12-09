from datetime import datetime

from app import config
from app.database import init_db
from app.models import ItemIn
from app.repository import get_cursor, list_items
from app.sync import run_sync
from collectors.base import BaseCollector


class FakeCollector(BaseCollector):
    name = "fake"

    def fetch(self, cursor):
        items = [
            ItemIn(
                source="fake",
                type="note",
                external_id=str(i),
                title=f"Item {i}",
                timestamp=datetime(2026, 12, 1, 10, 0),
            )
            for i in range(3)
        ]
        return items, "cursor-1"


def test_sync_saves_and_remembers(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "test.db")
    init_db()

    count = run_sync(FakeCollector())
    assert count == 3
    assert get_cursor("fake") == "cursor-1"

    run_sync(FakeCollector())
    assert len(list_items()) == 3