import logging

from app.repository import get_cursor, save_item, set_cursor
from collectors.base import BaseCollector

log = logging.getLogger(__name__)


def run_sync(collector: BaseCollector) -> int:
    cursor = get_cursor(collector.name)
    items, new_cursor = collector.fetch(cursor)

    for item in items:
        save_item(item)

    set_cursor(collector.name, new_cursor)
    log.info("Synced %s: %d items", collector.name, len(items))
    return len(items)