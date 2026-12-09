from abc import ABC, abstractmethod

from app.models import ItemIn


class BaseCollector(ABC):
    name: str = ""

    @abstractmethod
    def fetch(self, cursor: str | None) -> tuple[list[ItemIn], str | None]:
        """Return (new_items, new_cursor)."""