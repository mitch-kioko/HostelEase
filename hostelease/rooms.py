from abc import ABC, abstractmethod

from .exceptions import RoomFullError, ValidationError


class Room(ABC):
    """Shared data and rules for every room in the hostel."""

    DEFAULT_FEE = 0  # each subclass sets its own standard fee

    def __init__(self, room_number, fee=None):
        room_number = str(room_number).strip().upper()
        if not room_number:
            raise ValidationError("Room number cannot be empty.")
        self._room_number = room_number
        self.fee = self.DEFAULT_FEE if fee is None else fee
        self._occupants = []  # student IDs of the people in this room

    @property
    def room_number(self):
        return self._room_number

    @property
    def fee(self):
        return self._fee

    @fee.setter
    def fee(self, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValidationError("Fee must be a number.") from None
        if value <= 0:
            raise ValidationError("Fee must be greater than zero.")
        self._fee = value

    @property
    def occupants(self):
        """Returns a copy, so outside code cannot change the real list."""
        return list(self._occupants)

    @property
    @abstractmethod
    def capacity(self) -> int:
        """Number of beds in the room."""

    @abstractmethod
    def room_type(self) -> str:
        """Name of the room type, e.g. 'Single'."""

    def free_beds(self):
        return self.capacity - len(self._occupants)

    def is_full(self):
        return self.free_beds() == 0

    def is_vacant(self):
        return len(self._occupants) == 0

    def add_occupant(self, student_id):
        """The double-booking guard: refuse if there is no free bed."""
        if self.is_full():
            raise RoomFullError(
                f"Room {self.room_number} is full ({self.capacity}/{self.capacity})."
            )
        self._occupants.append(student_id)

    def remove_occupant(self, student_id):
        if student_id in self._occupants:
            self._occupants.remove(student_id)

    def describe(self):
        return (f"Room {self.room_number:<6} {self.room_type():<7} "
                f"beds {len(self._occupants)}/{self.capacity}  "
                f"fee KES {self.fee:,.0f}")

    def __str__(self):
        return self.describe()

    def to_dict(self):
        return {"type": self.room_type(), "room_number": self.room_number,
                "fee": self.fee, "occupants": self.occupants}


class SingleRoom(Room):
    DEFAULT_FEE = 30000

    def __init__(self, room_number, fee=None):
        super().__init__(room_number, fee)

    @property
    def capacity(self):
        return 1

    def room_type(self) -> str:
        return "Single"

    def describe(self):  # overrides Room.describe() and adds to it
        return super().describe() + "  (private)"


class DoubleRoom(Room):
    DEFAULT_FEE = 20000

    def __init__(self, room_number, fee=None):
        super().__init__(room_number, fee)

    @property
    def capacity(self):
        return 2

    def room_type(self) -> str:
        return "Double"

    def describe(self):  # overrides Room.describe() and adds to it
        return super().describe() + "  (shared)"


# Lets the Hostel turn the words "Single" or "Double" into the right class.
ROOM_TYPES = {"Single": SingleRoom, "Double": DoubleRoom}

def room_from_dict(data):
    """Rebuild the right kind of room from saved data."""
    room_class = ROOM_TYPES.get(data["type"])
    if room_class is None:
        raise ValidationError(f"Unknown room type: {data['type']}")
    room = room_class(data["room_number"], data["fee"])
    for student_id in data.get("occupants", []):
        room.add_occupant(student_id)
    return room