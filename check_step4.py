from hostelease.records import Booking, Payment
from hostelease.exceptions import ValidationError

# 1. Each new booking gets the next ID from the shared counter
b1 = Booking("251193BSIT", "A1", 30000)
b2 = Booking("251200BSCS", "B1", 20000)
print(b1)
print(b2)

# 2. Lifecycle: active -> ended, then it can't be ended again
print("B0001 active?", b1.is_active)
b1.end()
print("B0001 active?", b1.is_active)
try:
    b1.end()
except ValidationError as e:
    print("Refused:", e)

# 3. Payments: default method, and a custom one
p1 = Payment("251193BSIT", 10000)
p2 = Payment("251193BSIT", 5000, "M-Pesa", "SKD7H2K9LP")
print(p1)
print(p2)

# 4. Bad payments are refused
for amount, method in [(0, "Cash"), ("abc", "Cash"), (100, "Card")]:
    try:
        Payment("251193BSIT", amount, method)
    except ValidationError as e:
        print("Refused:", e)