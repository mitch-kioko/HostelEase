from .exceptions import HostelError
from .people import Student, Warden
from .hostel import Hostel
from .records import Payment


class Menu:
    def __init__(self, storage, input_func=input, output_func=print):
        self._storage = storage
        self._input = input_func      # can be replaced in tests to fake typing
        self._print = output_func
        self._hostel = None
        self._options = {
            "1": ("Add student", self.add_student),
            "2": ("View all students", self.view_students),
            "3": ("Search students", self.search_students),
            "4": ("Edit student", self.edit_student),
            "5": ("Delete student", self.delete_student),
            "6": ("Add room", self.add_room),
            "7": ("View rooms (all / vacant / available / occupied)", self.view_rooms),
            "8": ("Allocate room", self.allocate),
            "9": ("Vacate room", self.vacate),
            "10": ("Record payment", self.record_payment),
            "11": ("Student statement (balance)", self.statement),
            "12": ("Hostel summary", self.summary),
        }

    # ---------- input helpers: keep asking until the input is valid ----------
    def ask(self, prompt, required=True):
        while True:
            value = self._input(f"{prompt}: ").strip()
            if value or not required:
                return value
            self._print("  This field is required.")

    def ask_number(self, prompt, required=True):
        while True:
            value = self.ask(prompt, required)
            if not value and not required:
                return None
            try:
                number = float(value.replace(",", ""))
                if number > 0:
                    return number
                self._print("  Enter a number greater than zero.")
            except ValueError:
                self._print("  Enter a valid number, e.g. 15000.")

    def ask_choice(self, prompt, choices):
        lookup = {c.lower(): c for c in choices}
        while True:
            value = self.ask(f"{prompt} ({'/'.join(choices)})").lower()
            if value in lookup:
                return lookup[value]
            self._print(f"  Choose one of: {', '.join(choices)}")

    # ---------- start up ----------
    def load_or_create(self):
        hostel = self._storage.load()
        if hostel is None:
            self._print("No saved data found. Let's set up your hostel.")
            name = self.ask("Hostel name")
            warden = Warden(self.ask("Warden name"), self.ask("Warden phone"))
            hostel = Hostel(name, warden)
            self._storage.save(hostel)
        self._hostel = hostel
        return hostel

    def run(self):
        while True:
            try:
                self.load_or_create()
                break
            except HostelError as e:
                self._print(f"Error: {e}")
        hostel = self._hostel
        assert hostel is not None, "Hostel has not been loaded"
        self._print(f"\nWelcome to HostelEase - {hostel}")
        if hostel.warden:
            self._print(f"Logged in as {hostel.warden.describe()}")
        while True:
            self._print("\n========== MAIN MENU ==========")
            for key, (label, _) in self._options.items():
                self._print(f"{key:>3}. {label}")
            self._print("  0. Save and exit")
            choice = self.ask("Choose an option")
            if choice == "0":
                self._storage.save(self._hostel)
                self._print("Data saved. Goodbye!")
                return
            option = self._options.get(choice)
            if option is None:
                self._print("Invalid option, try again.")
                continue
            self.run_action(option[1])

    def run_action(self, action):
        """Runs one menu action. Any broken rule shows a message, not a crash."""
        try:
            changed = action()
            if changed:
                self._storage.save(self._hostel)
        except HostelError as e:
            self._print(f"  Error: {e}")
        except OSError as e:
            self._print(f"  Could not save data: {e}")

    # ---------- students ----------
    def add_student(self):
        student = Student(self.ask("Student ID (e.g. 251193BSIT)"),
                          self.ask("Full name"),
                          self.ask("Phone (e.g. 0712345678)"),
                          self.ask("Course", required=False))
        assert self._hostel is not None, "Hostel has not been loaded"
        self._hostel.add_student(student)
        self._print(f"  Added {student.describe()}")
        return True

    def view_students(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        students = self._hostel.list_students()
        if not students:
            self._print("  No students yet.")
        for s in students:
            booking = self._hostel.current_booking(s.student_id)
            room = f"Room {booking.room_number}" if booking else "no room"
            self._print(f"  {s.describe()} | {room} | balance KES {self._hostel.balance(s):,.0f}")

    def search_students(self):
        terms = self.ask("Search terms (separate with spaces)").split()
        assert self._hostel is not None, "Hostel has not been loaded"
        results = self._hostel.search_students(*terms)
        self._print(f"  {len(results)} match(es)")
        for s in results:
            self._print(f"  {s.describe()}")

    def edit_student(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        student = self._hostel.get_student(self.ask("Student ID"))
        self._print(f"  Editing {student.describe()} (leave blank to keep)")
        student.update(name=self.ask("New name", required=False),
                       phone=self.ask("New phone", required=False),
                       course=self.ask("New course", required=False))
        self._print(f"  Updated: {student.describe()}")
        return True

    def delete_student(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        student = self._hostel.get_student(self.ask("Student ID"))
        if self.ask_choice(f"Delete {student.name}?", ["y", "n"]) == "y":
            self._hostel.delete_student(student.student_id)
            self._print("  Student deleted.")
            return True
        return False

    # ---------- rooms ----------
    def add_room(self):
        room_type = self.ask_choice("Room type", ["Single", "Double"])
        number = self.ask("Room number (e.g. A1)")
        fee = self.ask_number("Fee per semester (blank = standard)", required=False)
        assert self._hostel is not None, "Hostel has not been loaded"
        room = self._hostel.create_room(room_type, number, fee)
        self._print(f"  Added {room.describe()}")
        return True

    def view_rooms(self):
        status = self.ask_choice("Show", ["all", "vacant", "available", "occupied"])
        assert self._hostel is not None, "Hostel has not been loaded"
        rooms = self._hostel.list_rooms(status)
        if not rooms:
            self._print("  No rooms to show.")
        for room in rooms:
            names = [self._hostel.get_student(sid).name for sid in room.occupants]
            who = ", ".join(names) if names else "empty"
            self._print(f"  {room.describe()} | {who}")   # polymorphic describe()

    def allocate(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        available = self._hostel.list_rooms("available")
        self._print("  Rooms with free beds: " +
                    (", ".join(r.room_number for r in available) or "none"))
        booking = self._hostel.allocate(self.ask("Student ID"), self.ask("Room number"))
        self._print(f"  Allocated. {booking}")
        return True

    def vacate(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        booking = self._hostel.vacate(self.ask("Student ID"))
        self._print(f"  Vacated. {booking}")
        return True

    # ---------- payments ----------
    def record_payment(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        student = self._hostel.get_student(self.ask("Student ID"))
        amount = self.ask_number("Amount (KES)")
        method = self.ask_choice("Method", list(Payment.METHODS))
        reference = self.ask("Receipt/reference no.", required=False)
        payment = self._hostel.record_payment(student.student_id, amount, method, reference)
        self._print(f"  Recorded. {payment}")
        self._print(f"  New balance: KES {self._hostel.balance(student):,.0f}")
        return True

    def statement(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        student = self._hostel.get_student(self.ask("Student ID"))
        self._print(f"  Statement for {student.describe()}")
        for b in self._hostel.list_bookings():
            if b.student_id == student.student_id:
                self._print(f"    {b}")
        for p in self._hostel.payments_for(student.student_id):
            self._print(f"    {p}")
        bal = self._hostel.balance(student)
        label = "owes" if bal > 0 else "credit" if bal < 0 else "fully paid"
        self._print(f"  Balance: KES {abs(bal):,.0f} ({label})")

    def summary(self):
        assert self._hostel is not None, "Hostel has not been loaded"
        s = self._hostel.summary()
        self._print(f"  {self._hostel.name}")
        self._print(f"  Rooms: {s['rooms']} | Beds used: {s['beds_used']}/{s['beds']}")
        self._print(f"  Students: {s['students']} | Total owed: KES {s['total_owed']:,.0f}")