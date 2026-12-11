class HostelError(Exception):
    """Base class for all HostelEase errors."""


class ValidationError(HostelError):
    """Invalid input, e.g. empty name or negative amount."""


class NotFoundError(HostelError):
    """A student, room or booking does not exist."""


class DuplicateError(HostelError):
    """A student or room with that ID already exists."""


class RoomFullError(HostelError):
    """The room has no free bed - this is what stops double-booking."""


class AlreadyAllocatedError(HostelError):
    """The student already has a room."""