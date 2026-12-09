from app import config
from app.database import init_db
from app.repository import list_items
from app.sync import run_sync
from collectors.notes import NotesCollector


def test_notes_collector(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "test.db")
    init_db()

    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "idea.md").write_text("# My idea\nBuild a Jarvis.", encoding="utf-8")
    (notes / "todo.txt").write_text("buy milk", encoding="utf-8")
    (notes / "photo.png").write_text("ignore me", encoding="utf-8")

    collector = NotesCollector(notes)
    assert run_sync(collector) == 2
    assert run_sync(collector) == 0

    titles = {item.title for item in list_items()}
    assert titles == {"My idea", "todo"}