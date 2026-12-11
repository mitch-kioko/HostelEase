import os
import inspect
import tempfile
import unittest

from hostelease import (AlreadyAllocatedError, DoubleRoom, DuplicateError,
                        Hostel, JsonStorage, NotFoundError, Person, Room,
                        RoomFullError, SingleRoom, Student, ValidationError,
                        Warden)
from hostelease.menu import Menu


def make_hostel():
    """A small hostel used by many tests."""
    hostel = Hostel("Test Hostel", Warden("Kim Kardashian", "0788226622"))
    hostel.create_rooms(("Single", "A1"), ("Double", "B1"))
    hostel.add_student(Student("S1", "Lynn Njeri", "0734466239", "BSIT"))
    hostel.add_student(Student("S2", "Bill Kamau", "0723456789", "BBIT"))
    hostel.add_student(Student("S3", "Chris Mutua", "0734567890", "BBA"))
    return hostel


class TestStudents(unittest.TestCase):
    def test_valid_student(self):
        s = Student("s1", "lynn njeri", "0711111111")
        self.assertEqual(s.student_id, "S1")       # changed to upper case
        self.assertEqual(s.name, "Lynn Njeri")      # changed to title case
        self.assertEqual(s.role(), "Student")

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValidationError):
            Student("S1", "L", "0711111111")          # name too short
        with self.assertRaises(ValidationError):
            Student("S1", "Lynn", "07abc")             # bad phone
        with self.assertRaises(ValidationError):
            Student("S-1", "Lynn", "0711111111")       # bad ID

    def test_student_id_is_read_only(self):
        s = Student("S1", "Lynn Njeri", "0711111111")
        with self.assertRaises(AttributeError):
            setattr(s, "student_id", "S9")

    def test_update_keeps_blank_fields(self):
        s = Student("S1", "Lynn Njeri", "0711111111", "BSIT")
        s.update(name="", phone="0799999999", course=None)
        self.assertEqual((s.name, s.phone, s.course), ("Lynn Njeri", "0799999999", "BSIT"))

    def test_abstract_classes_cLynnot_be_created(self):
        # Person is abstract because 'role' is not implemented.
        self.assertTrue(inspect.isabstract(Person))
        self.assertTrue(inspect.isabstract(Room))

    def test_duplicate_and_search(self):
        hostel = make_hostel()
        with self.assertRaises(DuplicateError):
            hostel.add_student(Student("S1", "Other", "0700000001"))
        found = hostel.search_students("Lynn", "bbit")
        self.assertEqual([s.student_id for s in found], ["S1", "S2"])


class TestRoomsPolymorphism(unittest.TestCase):
    def test_capacity_and_fee_differ_by_type(self):
        rooms = [SingleRoom("A1"), DoubleRoom("B1"), DoubleRoom("B2", 18000)]
        self.assertEqual([r.capacity for r in rooms], [1, 2, 2])
        self.assertEqual([r.fee for r in rooms], [30000, 20000, 18000])
        self.assertIn("private", rooms[0].describe())
        self.assertIn("shared", rooms[1].describe())

    def test_occupants_cLynnot_be_changed_from_outside(self):
        room = SingleRoom("A1")
        room.occupants.append("HACK")
        self.assertEqual(room.occupants, [])

    def test_bad_fee_and_type(self):
        with self.assertRaises(ValidationError):
            SingleRoom("A1", -5)
        with self.assertRaises(ValidationError):
            make_hostel().create_room("Triple", "C1")


class TestAllocation(unittest.TestCase):
    def setUp(self):
        """Runs before EVERY test in this class, so each starts fresh."""
        self.hostel = make_hostel()

    def test_no_double_booking_single_room(self):
        self.hostel.allocate("S1", "A1")
        with self.assertRaises(RoomFullError):
            self.hostel.allocate("S2", "A1")

    def test_double_room_takes_two_only(self):
        self.hostel.allocate("S1", "B1")
        self.hostel.allocate("S2", "B1")
        with self.assertRaises(RoomFullError):
            self.hostel.allocate("S3", "B1")

    def test_student_cLynnot_hold_two_rooms(self):
        self.hostel.allocate("S1", "A1")
        with self.assertRaises(AlreadyAllocatedError):
            self.hostel.allocate("S1", "B1")

    def test_vacate_frees_bed_and_ends_booking(self):
        booking = self.hostel.allocate("S1", "A1")
        self.hostel.vacate("S1")
        self.assertFalse(booking.is_active)
        self.assertTrue(self.hostel.get_room("A1").is_vacant())
        self.hostel.allocate("S2", "A1")        # room can be used again

    def test_room_lists(self):
        self.hostel.allocate("S1", "B1")
        nums = lambda rooms: [r.room_number for r in rooms]
        self.assertEqual(nums(self.hostel.list_rooms("vacant")), ["A1"])
        self.assertEqual(nums(self.hostel.list_rooms("occupied")), ["B1"])
        self.assertEqual(nums(self.hostel.list_rooms("available")), ["A1", "B1"])

    def test_unknown_ids(self):
        with self.assertRaises(NotFoundError):
            self.hostel.allocate("NOPE", "A1")
        with self.assertRaises(NotFoundError):
            self.hostel.allocate("S1", "Z9")
        with self.assertRaises(NotFoundError):
            self.hostel.vacate("S1")


class TestPayments(unittest.TestCase):
    def setUp(self):
        self.hostel = make_hostel()
        self.hostel.allocate("S1", "A1")        # charged 30,000

    def test_balance(self):
        self.hostel.record_payment("S1", 10000, "M-Pesa", "ABC123")
        self.assertEqual(self.hostel.balance("S1"), 20000)
        # same answer whether we pass an ID or a Student object
        self.assertEqual(self.hostel.balance(self.hostel.get_student("S1")), 20000)

    def test_invalid_payment(self):
        with self.assertRaises(ValidationError):
            self.hostel.record_payment("S1", 0)
        with self.assertRaises(ValidationError):
            self.hostel.record_payment("S1", 100, "Card")

    def test_cLynnot_delete_student_with_room_or_debt(self):
        with self.assertRaises(ValidationError):
            self.hostel.delete_student("S1")     # still has a room
        self.hostel.vacate("S1")
        with self.assertRaises(ValidationError):
            self.hostel.delete_student("S1")     # still owes money
        self.hostel.record_payment("S1", 30000)
        self.hostel.delete_student("S1")
        with self.assertRaises(NotFoundError):
            self.hostel.get_student("S1")


class TestStorage(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        hostel = make_hostel()
        hostel.allocate("S1", "B1")
        hostel.record_payment("S1", 5000)
        with tempfile.TemporaryDirectory() as folder:
            storage = JsonStorage(os.path.join(folder, "data.json"))
            storage.save(hostel)
            loaded = storage.load()
        assert loaded is not None
        self.assertEqual(loaded.to_dict(), hostel.to_dict())
        self.assertIsInstance(loaded.get_room("B1"), DoubleRoom)
        with self.assertRaises(AlreadyAllocatedError):
            loaded.allocate("S1", "A1")          # rules still work after loading

    def test_missing_file_returns_none(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(JsonStorage(os.path.join(folder, "x.json")).load())


class TestMenu(unittest.TestCase):
    """Drives the menu with fake keyboard input."""

    def run_menu(self, keys, folder):
        outputs = []
        keys = iter(keys)
        menu = Menu(JsonStorage(os.path.join(folder, "d.json")),
                    input_func=lambda _: next(keys), output_func=outputs.append)
        menu.run()
        return "\n".join(map(str, outputs))

    def test_full_session_with_bad_input(self):
        with tempfile.TemporaryDirectory() as folder:
            out = self.run_menu([
                "AIU Hostel", "Jane Warden", "0700000000",       # first-run setup
                "1", "S1", "Lynn Njeri", "0711111111", "BSIT",    # add student
                "6", "single", "A1", "",                         # add room, standard fee
                "8", "S1", "A1",                                 # allocate
                "1", "S2", "Bill Kamau", "0722222222", "",
                "8", "S2", "A1",                                 # room full -> error
                "10", "S1", "abc", "-5", "10000", "cash", "",    # bad amounts re-asked
                "99",                                            # invalid option
                "0",
            ], folder)
            self.assertIn("is full", out)
            self.assertIn("Enter a valid number", out)
            self.assertIn("New balance: KES 20,000", out)
            self.assertIn("Invalid option", out)
            # the data is still there after a restart
            out2 = self.run_menu(["11", "S1", "0"], folder)
            self.assertIn("KES 20,000 (owes)", out2)


if __name__ == "__main__":
    unittest.main()