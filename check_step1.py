from hostelease.exceptions import RoomFullError, HostelError

print(issubclass(RoomFullError, HostelError))

try:
    raise RoomFullError("Room A1 is full")
except HostelError as e:
    print("Caught:", e)