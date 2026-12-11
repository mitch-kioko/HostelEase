from datetime import date

from .exceptions import ValidationError


class Booking:
    """Links one student to one room, and records the fee charged."""

    _next_number = 1  # class attribute: shared by ALL Booking objects

    def __init__(self, student_id, room_number, fee, start=None,
                 end=None, booking_id=None):
        # booking_id, start and end are only given when loading saved data (Step 6)
        if booking_id is None:
            booking_id = f"B{Booking._next_number:04d}"
        Booking._next_number = max(Booking._next_number, int(booking_id[1:]) + 1)

        self._booking_id = booking_id
        self._student_id = student_id
        self._room_number = room_number
        self._fee = float(fee)            # fixed when the room is allocated
        self._start = start or date.today().isoformat()
        self._end = end                   # None means the booking is still active

    @property
    def booking_id(self):
        return self._booking_id

    @property
    def student_id(self):
        return self._student_id

    @property
    def room_number(self):
        return self._room_number

    @property
    def fee(self):
        return self._fee

    @property
    def is_active(self):
        return self._end is None

    def end(self, on=None):
        """The student moves out: the booking's active life ends."""
        if not self.is_active:
            raise ValidationError(f"Booking {self.booking_id} has already ended.")
        self._end = on or date.today().isoformat()

    def __str__(self):
        status = "ACTIVE" if self.is_active else f"ended {self._end}"
        return (f"{self.booking_id}: {self.student_id} -> Room {self.room_number} "
                f"from {self._start}, KES {self.fee:,.0f} [{status}]")

    def to_dict(self):
        return {"booking_id": self.booking_id, "student_id": self.student_id,
                "room_number": self.room_number, "fee": self.fee,
                "start": self._start, "end": self._end}

    @classmethod
    def from_dict(cls, data):
        return cls(data["student_id"], data["room_number"], data["fee"],
                   data["start"], data["end"], data["booking_id"])

class Payment:
    """A record that a student paid an amount. HostelEase only records
    payments; it never handles money or stores account details."""

    METHODS = ("Cash", "Bank", "M-Pesa")
    _next_number = 1

    def __init__(self, student_id, amount, method="Cash", reference="",
                 paid_on=None, payment_id=None):
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValidationError("Amount must be a number.") from None
        if amount <= 0:
            raise ValidationError("Amount must be greater than zero.")
        if method not in self.METHODS:
            raise ValidationError(f"Method must be one of: {', '.join(self.METHODS)}")
        if payment_id is None:
            payment_id = f"P{Payment._next_number:04d}"
        Payment._next_number = max(Payment._next_number, int(payment_id[1:]) + 1)

        self._payment_id = payment_id
        self._student_id = student_id
        self._amount = amount
        self._method = method
        self._reference = str(reference).strip()
        self._paid_on = paid_on or date.today().isoformat()

    @property
    def payment_id(self):
        return self._payment_id

    @property
    def student_id(self):
        return self._student_id

    @property
    def amount(self):
        return self._amount

    def __str__(self):
        ref = f" ref {self._reference}" if self._reference else ""
        return (f"{self.payment_id}: {self.student_id} paid KES {self.amount:,.0f} "
                f"by {self._method}{ref} on {self._paid_on}")

    def to_dict(self):
        return {"payment_id": self.payment_id, "student_id": self.student_id,
                "amount": self.amount, "method": self._method,
                "reference": self._reference, "paid_on": self._paid_on}

    @classmethod
    def from_dict(cls, data):
        return cls(data["student_id"], data["amount"], data["method"],
                   data.get("reference", ""), data["paid_on"], data["payment_id"])