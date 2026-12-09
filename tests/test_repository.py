from datetime import datetime

from app import config
from app.database import init_db
from app.models import ItemIn
from app.repository import list_items, save_item


def make_item(external_id, title):
    return ItemIn(
        source="notes",
        type="note",
        external_id=external_id,
        title=title,
        content="hello world",
        timestamp=datetime(2026, 12, 1, 10, 0),
        participants=["me"],
    )


def test_save_and_list(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "test.db")
    init_db()

    save_item(make_item("a1", "First"))
    items = list_items()

    assert len(items) == 1
    assert items[0].title == "First"


def test_no_duplicates(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "test.db")
    init_db()

    save_item(make_item("a1", "First"))
    save_item(make_item("a1", "First edited"))
    items = list_items()

    assert len(items) == 1
    assert items[0].title == "First edited"