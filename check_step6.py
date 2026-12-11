from hostelease.hostel import Hostel
from hostelease.people import Student, Warden
from hostelease.rooms import DoubleRoom
from hostelease.storage import JsonStorage
from hostelease.exceptions import HostelError

storage = JsonStorage("test_data.json")

# 1. Build a hostel and save it
hostel = Hostel("AIU Hostel", Warden("Jack Jones", "0711000111"))
hostel.create_rooms(("Single", "A1"), ("Double", "B1"))
hostel.add_student(Student("S1", "Yunita Wanjiru", "0712345678", "BSc IT"))
hostel.allocate("S1", "B1")
hostel.record_payment("S1", 5000, "M-Pesa", "SKD7H2K9LP")
storage.save(hostel)
print("Saved to", storage.path)

# 2. Load it back into a brand-new object
loaded = storage.load()
print("Loaded:", loaded)
if loaded is not None and hasattr(loaded, 'warden') and loaded.warden is not None:
    print("Warden:", loaded.warden.describe())
else:
    print("Warden: Not available")
if loaded is not None:
    print("Balance:", loaded.balance("S1"))
else:
    print("Balance: Not available")
print("B1 is a DoubleRoom?", loaded is not None and isinstance(loaded.get_room("B1"), DoubleRoom))
print("Same data?", loaded is not None and loaded.to_dict() == hostel.to_dict())

# 3. The rules still work after loading
if loaded is not None:
    try:
        loaded.allocate("S1", "A1")
    except HostelError as e:
        print("Refused:", e)