def get_cursor(source: str) -> str | None:
    conn = get_connection()
    row = conn.execute(
        "SELECT cursor FROM sync_state WHERE source = ?", (source,)
    ).fetchone()
    conn.close()
    return row["cursor"] if row else None


def set_cursor(source: str, cursor: str | None) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO sync_state (source, last_sync, cursor)
        VALUES (?, ?, ?)
        ON CONFLICT (source) DO UPDATE SET
            last_sync = excluded.last_sync,
            cursor = excluded.cursor
        """,
        (source, datetime.now().isoformat(), cursor),
    )
    conn.commit()
    conn.close()

import json
from datetime import datetime

from app.database import get_connection
from app.models import ItemIn, ItemOut


def save_item(item: ItemIn) -> None:
    raw = json.dumps(item.raw, default=str) if item.raw is not None else None
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO items
            (source, type, external_id, title, content,
             timestamp, participants, url, raw)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (source, external_id) DO UPDATE SET
            type = excluded.type,
            title = excluded.title,
            content = excluded.content,
            timestamp = excluded.timestamp,
            participants = excluded.participants,
            url = excluded.url,
            raw = excluded.raw
        """,
        (
            item.source,
            item.type,
            item.external_id,
            item.title,
            item.content,
            item.timestamp.isoformat(),
            json.dumps(item.participants),
            item.url,
            raw,
        ),
    )
    conn.commit()
    conn.close()


def row_to_item(row) -> ItemOut:
    return ItemOut(
        id=row["id"],
        source=row["source"],
        type=row["type"],
        external_id=row["external_id"],
        title=row["title"],
        content=row["content"],
        timestamp=row["timestamp"],
        participants=json.loads(row["participants"] or "[]"),
        url=row["url"],
        raw=json.loads(row["raw"]) if row["raw"] else None,
    )


def list_items(
    source: str | None = None,
    type: str | None = None,
    since: datetime | None = None,
    until: datetime | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ItemOut]:
    query = "SELECT * FROM items WHERE 1=1"
    params = []
    if source:
        query += " AND source = ?"
        params.append(source)
    if type:
        query += " AND type = ?"
        params.append(type)
    if since:
        query += " AND timestamp >= ?"
        params.append(since.isoformat())
    if until:
        query += " AND timestamp <= ?"
        params.append(until.isoformat())
    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [row_to_item(r) for r in rows]