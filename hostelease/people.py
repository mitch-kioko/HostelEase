from abc import ABC, abstractmethod

from .exceptions import ValidationError


class Person(ABC):
    """Common data and behaviour for anyone recorded in the system."""

    def __init__(self, name, phone):
        self.name = name      # goes through the setter below, so it is checked
        self.phone = phone

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if len(value) < 2:
            raise ValidationError("Name must have at least 2 characters.")
        self._name = value.title()

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        value = str(value).strip().replace(" ", "")
        digits = value[1:] if value.startswith("+") else value
        if not digits.isdigit() or not 9 <= len(digits) <= 13:
            raise ValidationError("Phone must be 9-13 digits, e.g. 0712345678.")
        self._phone = value

    @abstractmethod
    def role(self) -> str:
        """Every kind of person must say what role they have."""

    def describe(self):
        return f"{self.role()}: {self.name} ({self.phone})"

    def __str__(self):
        return self.describe()


class Student(Person):
    """A student who can be given a room and make payments."""

    def __init__(self, student_id, name, phone, course="Not set"):
        super().__init__(name, phone)          # let Person check name and phone
        student_id = str(student_id).strip().upper()
        if not student_id.isalnum():
            raise ValidationError("Student ID must be letters and digits only.")
        self._student_id = student_id          # no setter, so it is read-only
        self.course = course

    @property
    def student_id(self):
        return self._student_id

    @property
    def course(self):
        return self._course

    @course.setter
    def course(self, value):
        value = str(value).strip()
        self._course = value if value else "Not set"

    def update(self, **changes):
        """Change name, phone or course. Blank values are skipped."""
        allowed = {"name", "phone", "course"}
        unknown = set(changes) - allowed
        if unknown:
            raise ValidationError(f"Cannot edit: {', '.join(sorted(unknown))}")
        for field, value in changes.items():
            if value not in (None, ""):
                setattr(self, field, value)    # still goes through the setters

    def role(self) -> str:
        return "Student"

    def describe(self):                        # overrides Person.describe()
        return f"[{self.student_id}] {self.name} - {self.course} - {self.phone}"

    def to_dict(self):
        return {"student_id": self.student_id, "name": self.name,
                "phone": self.phone, "course": self.course}

    @classmethod
    def from_dict(cls, data):
        """Alternative constructor: rebuild a Student from saved data."""
        return cls(data["student_id"], data["name"], data["phone"], data.get("course", ""))

class Warden(Person):
    """The person who manages the hostel."""

    def __init__(self, name, phone, staff_no="W001"):
        super().__init__(name, phone)
        self._staff_no = staff_no

    @property
    def staff_no(self):
        return self._staff_no

    def role(self) -> str:
        return "Warden"

    def describe(self):                        # overrides Person.describe()
        return f"Warden {self.name} (Staff No. {self.staff_no}, {self.phone})"

    def to_dict(self):
        return {"name": self.name, "phone": self.phone, "staff_no": self.staff_no}

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["phone"], data.get("staff_no", "W001"))