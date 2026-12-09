from datetime import datetime, timezone
from pathlib import Path

from app.models import ItemIn
from collectors.base import BaseCollector

EXTENSIONS = {".md", ".txt"}


class NotesCollector(BaseCollector):
    name = "notes"

    def __init__(self, folder):
        self.folder = Path(folder)

    def fetch(self, cursor):
        if not self.folder.exists():
            return [], cursor

        last_seen = float(cursor) if cursor else 0.0
        newest = last_seen
        items = []

        for path in sorted(self.folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
                continue
            mtime = path.stat().st_mtime
            if mtime <= last_seen:
                continue
            newest = max(newest, mtime)
            text = path.read_text(encoding="utf-8", errors="ignore")
            items.append(self.build_item(path, text, mtime))

        return items, str(newest)

    def build_item(self, path, text, mtime):
        title = path.stem
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break

        relative = path.relative_to(self.folder).as_posix()
        return ItemIn(
            source="notes",
            type="note",
            external_id=relative,
            title=title,
            content=text,
                        timestamp=datetime.fromtimestamp(mtime, tz=timezone.utc),
            url=path.resolve().as_uri(),
            raw={"path": relative},
        )