import csv
import re
import sys

with open(sys.argv[1], encoding="utf-8", newline="") as f:
    rows = list(enumerate(csv.DictReader(f), start=2))  # tolgoi = 1-r mur

print("Нийт мөр:", len(rows))

emails = {}  # email -> [muriin dugaaruud]

for n, r in rows:
    # hooson talbar
    for col, val in r.items():
        if not (val or "").strip():
            print(f"Мөр {n}: {col} хоосон")

    # email format
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", r["email"]):
        print(f"Мөр {n}: email формат буруу")

    # nas
    try:
        age = int(r["age"])
    except ValueError:
        print(f"Мөр {n}: нас тоо биш")
    else:
        if not (0 < age < 120):
            print(f"Мөр {n}: нас мужаас гадуур")

    emails.setdefault(r["email"], []).append(n)

# davhardsan email
for email, nums in emails.items():
    if len(nums) > 1:
        print(f"Давхардсан email: {email}, мөрүүд: {nums}")
