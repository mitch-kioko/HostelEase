"""HostelEase - a hostel management system demonstrating OOP in Python."""

from .exceptions import (AlreadyAllocatedError, DuplicateError, HostelError,
                         NotFoundError, RoomFullError, ValidationError)
from .hostel import Hostel
from .people import Person, Student, Warden
from .records import Booking, Payment
from .rooms import DoubleRoom, Room, SingleRoom
from .storage import JsonStorage, Storage