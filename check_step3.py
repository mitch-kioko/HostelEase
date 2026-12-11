from hostelease.rooms import Room, SingleRoom, DoubleRoom
from hostelease.exceptions import RoomFullError, ValidationError
from inspect import isabstract

# 1. Polymorphism: one loop, different behaviour per room type
rooms = [SingleRoom("a1"), DoubleRoom("b1"), DoubleRoom("b2", 18000)]
for room in rooms:
    print(room.describe(), "| capacity:", room.capacity)

# 2. Double-booking is blocked
single = rooms[0]
single.add_occupant("251193BSIT")
try:
    single.add_occupant("251200BSCS")
except RoomFullError as e:
    print("Refused:", e)

# 3. A double room takes exactly two
double = rooms[1]
double.add_occupant("S1")
double.add_occupant("S2")
print("B1 full?", double.is_full())

# 4. Encapsulation: changing the copy does not change the room
double.occupants.append("SNEAKY")
print("B1 occupants:", double.occupants)

# 5. Validation and abstraction
try:
    SingleRoom("a2", -500)
except ValidationError as e:
    print("Refused:", e)
if isabstract(Room):
    print("Refused: Room is abstract")