import json
import os
from abc import ABC, abstractmethod

from .exceptions import HostelError
from .hostel import Hostel


class Storage(ABC):
    """Says WHAT storage must do, not HOW."""

    @abstractmethod
    def save(self, hostel):
        """Store the hostel's data."""

    @abstractmethod
    def load(self) -> Hostel | None:
        """Return a Hostel, or None if nothing has been saved yet."""


class JsonStorage(Storage):
    def __init__(self, path="hostel_data.json"):
        self._path = path

    @property
    def path(self):
        return self._path

    def save(self, hostel):
        # Write to a temporary file first, then swap it in,
        # so a crash halfway through cannot damage the saved data.
        temp_path = self._path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(hostel.to_dict(), f, indent=2)
        os.replace(temp_path, self._path)

    def load(self) -> Hostel | None:
        if not os.path.exists(self._path):
            return None
        try:
            with open(self._path, encoding="utf-8") as f:
                return Hostel.from_dict(json.load(f))
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise HostelError(f"Data file '{self._path}' is damaged: {e}") from e