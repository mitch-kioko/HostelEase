import inspect

from hostelease.people import Person, Student, Warden
from hostelease.exceptions import ValidationError

# 1. Creating objects
s = Student("251193bsit", "Yunita Wanjiru", "0712345678", "BSc IT")
w = Warden("Jack Jones", "0711000111")
print(s)
print(w)

# 2. Polymorphism: same method call, different result
for person in [s, w]:
    print(person.role())

# 3. Encapsulation: bad data is refused
try:
    s.phone = "07abc"
except ValidationError as e:
    print("Refused:", e)

try:
    setattr(s, "student_id", "HACKED")
except AttributeError:
    print("Refused: student ID is read-only")

# 4. Abstraction: Person cannot be created on its own
if inspect.isabstract(Person):
    print("Refused: Person is abstract")

# 5. Editing with keyword arguments
s.update(course="BSc Computer Science", phone="")
print(s)