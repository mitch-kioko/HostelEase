from functools import singledispatchmethod

from .exceptions import (AlreadyAllocatedError, DuplicateError, NotFoundError,
                         ValidationError)
from .people import Student, Warden
from .records import Booking, Payment
from .rooms import ROOM_TYPES, room_from_dict


class Hostel:
    def __init__(self, name, warden=None):
        name = str(name).strip()
        if not name:
            raise ValidationError("Hostel name cannot be empty.")
        self._name = name
        self._warden = warden          # aggregation: the warden exists on their own
        self._rooms = {}               # room_number -> Room   (composition)
        self._students = {}            # student_id  -> Student
        self._bookings = []
        self._payments = []

    @property
    def name(self):
        return self._name

    @property
    def warden(self):
        return self._warden

    # ================= ROOMS =================
    def create_room(self, room_type, room_number, fee=None):
        """Composition: the hostel builds the room itself."""
        room_type = str(room_type).strip().title()
        room_class = ROOM_TYPES.get(room_type)
        if room_class is None:
            raise ValidationError(f"Room type must be one of: {', '.join(ROOM_TYPES)}")
        room = room_class(room_number, fee)
        if room.room_number in self._rooms:
            raise DuplicateError(f"Room {room.room_number} already exists.")
        self._rooms[room.room_number] = room
        return room

    def create_rooms(self, *specs):
        """Variable-length arguments: create many rooms in one call."""
        return [self.create_room(*spec) for spec in specs]

    def get_room(self, room_number):
        room = self._rooms.get(str(room_number).strip().upper())
        if room is None:
            raise NotFoundError(f"No room numbered {room_number}.")
        return room

    def list_rooms(self, status="all"):
        """Default argument: all rooms, or only vacant / available / occupied."""
        filters = {
            "all": lambda r: True,
            "vacant": lambda r: r.is_vacant(),
            "available": lambda r: not r.is_full(),
            "occupied": lambda r: not r.is_vacant(),
        }
        if status not in filters:
            raise ValidationError(f"Status must be one of: {', '.join(filters)}")
        rooms = sorted(self._rooms.values(), key=lambda r: r.room_number)
        return [r for r in rooms if filters[status](r)]

    # ================= STUDENTS =================
    def add_student(self, student):
        if not isinstance(student, Student):
            raise ValidationError("Only Student objects can be added.")
        if student.student_id in self._students:
            raise DuplicateError(f"Student {student.student_id} already exists.")
        self._students[student.student_id] = student
        return student

    def get_student(self, student_id):
        student = self._students.get(str(student_id).strip().upper())
        if student is None:
            raise NotFoundError(f"No student with ID {student_id}.")
        return student

    def list_students(self):
        return sorted(self._students.values(), key=lambda s: s.student_id)

    def search_students(self, *terms):
        """Variable-length arguments: match ID, name or course against ANY term."""
        terms = [t.strip().lower() for t in terms if t and t.strip()]
        if not terms:
            raise ValidationError("Give at least one search term.")
        results = []
        for s in self.list_students():
            text = f"{s.student_id} {s.name} {s.course}".lower()
            if any(t in text for t in terms):
                results.append(s)
        return results

    def delete_student(self, student_id):
        """Refused while the student has a room or owes money."""
        student = self.get_student(student_id)
        if self.current_booking(student.student_id):
            raise ValidationError(f"{student.name} still has a room; vacate first.")
        if self.balance(student) > 0:
            raise ValidationError(f"{student.name} still owes KES {self.balance(student):,.0f}.")
        del self._students[student.student_id]

    # ================= BOOKINGS =================
    def current_booking(self, student_id):
        for b in self._bookings:
            if b.student_id == student_id and b.is_active:
                return b
        return None

    def allocate(self, student_id, room_number):
        """Two checks stop double-booking:
        1. the student must not already have a room
        2. the room must have a free bed (Room.add_occupant checks this)"""
        student = self.get_student(student_id)
        room = self.get_room(room_number)
        existing = self.current_booking(student.student_id)
        if existing:
            raise AlreadyAllocatedError(
                f"{student.name} is already in Room {existing.room_number}."
            )
        room.add_occupant(student.student_id)      # may raise RoomFullError
        booking = Booking(student.student_id, room.room_number, room.fee)
        self._bookings.append(booking)
        return booking

    def vacate(self, student_id):
        student = self.get_student(student_id)
        booking = self.current_booking(student.student_id)
        if booking is None:
            raise NotFoundError(f"{student.name} does not have a room.")
        self.get_room(booking.room_number).remove_occupant(student.student_id)
        booking.end()
        return booking

    def list_bookings(self, active_only=False):
        return [b for b in self._bookings if b.is_active or not active_only]

    # ================= PAYMENTS =================
    def record_payment(self, student_id, amount, method="Cash", reference=""):
        student = self.get_student(student_id)
        payment = Payment(student.student_id, amount, method, reference)
        self._payments.append(payment)
        return payment

    def payments_for(self, student_id):
        return [p for p in self._payments if p.student_id == student_id]

    @singledispatchmethod
    def balance(self, student) -> int:
        """Accepts a Student object OR a student ID string."""
        raise ValidationError("balance() needs a Student or a student ID.")

    @balance.register(Student)
    def _(self, student: Student):
        charged = sum(b.fee for b in self._bookings if b.student_id == student.student_id)
        paid = sum(p.amount for p in self.payments_for(student.student_id))
        return charged - paid

    @balance.register
    def _(self, student_id: str):
        return self.balance(self.get_student(student_id))

    # ================= REPORTS =================
    def summary(self):
        rooms = list(self._rooms.values())
        beds = sum(r.capacity for r in rooms)           # polymorphic capacity
        used = sum(len(r.occupants) for r in rooms)
        owed = sum(max(self.balance(s), 0) for s in self._students.values())
        return {"rooms": len(rooms), "beds": beds, "beds_used": used,
                "students": len(self._students), "total_owed": owed}

    def __str__(self):
        s = self.summary()
        return (f"{self.name}: {s['rooms']} rooms, {s['beds_used']}/{s['beds']} beds used, "
                f"{s['students']} students")

        # ================= SAVE / LOAD =================
    def to_dict(self):
        return {
            "name": self.name,
            "warden": self._warden.to_dict() if self._warden else None,
            "rooms": [r.to_dict() for r in self._rooms.values()],
            "students": [s.to_dict() for s in self._students.values()],
            "bookings": [b.to_dict() for b in self._bookings],
            "payments": [p.to_dict() for p in self._payments],
        }

    @classmethod
    def from_dict(cls, data):
        warden = Warden.from_dict(data["warden"]) if data.get("warden") else None
        hostel = cls(data["name"], warden)
        for r in data.get("rooms", []):
            room = room_from_dict(r)
            hostel._rooms[room.room_number] = room
        for s in data.get("students", []):
            hostel.add_student(Student.from_dict(s))
        hostel._bookings = [Booking.from_dict(b) for b in data.get("bookings", [])]
        hostel._payments = [Payment.from_dict(p) for p in data.get("payments", [])]
        return hostel