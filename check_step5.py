from hostelease.hostel import Hostel
from hostelease.people import Student, Warden
from hostelease.exceptions import HostelError

hostel = Hostel("AIU Hostel", Warden("Jack Jones", "0711000111"))

# Composition + variable-length arguments: the hostel builds its rooms
hostel.create_rooms(("Single", "A1"), ("Double", "B1"), ("Double", "B2", 18000))

hostel.add_student(Student("S1", "Yunita Wanjiru", "0712345678", "BSc IT"))
hostel.add_student(Student("S2", "Brian Mwangi", "0723456789", "BBIT"))
hostel.add_student(Student("S3", "Kevin Ochieng", "0734567890", "BSc IT"))

# Allocation
print(hostel.allocate("S1", "A1"))
print(hostel.allocate("S2", "B1"))

# Every rule break is caught by ONE except block (inheritance from Step 1)
for student_id, room in [("S3", "A1"), ("S1", "B2"), ("S9", "B1"), ("S3", "Z9")]:
    try:
        hostel.allocate(student_id, room)
    except HostelError as e:
        print("Refused:", e)

# Default argument: list_rooms() with and without a status
print("Vacant:", [r.room_number for r in hostel.list_rooms("vacant")])
print("All:", [r.room_number for r in hostel.list_rooms()])

# Payments and balance: an ID or a Student object both work
hostel.record_payment("S1", 10000, "M-Pesa", "SKD7H2K9LP")
print("Balance by ID:     ", hostel.balance("S1"))
print("Balance by object: ", hostel.balance(hostel.get_student("S1")))

# Search with any number of terms
print("Search:", [s.name for s in hostel.search_students("brian", "kevin")])

# Vacate, then the room is free again
hostel.vacate("S1")
print(hostel.allocate("S3", "A1"))

print(hostel)