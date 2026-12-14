#!/usr/bin/env python3
"""
Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгах скрипт (ӨӨРӨӨ бичсэн).

Ажиллуулах:  python3 check_data.py users.csv
Багана:      name,email,age,country,role

Шалгадаг:
  - мөрийн тоо (толгой = 1, эхний өгөгдөл = 2)
  - и-мэйлийн давхардал
  - и-мэйлийн формат (яг нэг '@', дараа нь '.')
  - насны муж (0 < age < 120, бүхэл тоо байх)
  - хоосон талбар (name, email, age, country, role)
Асуудал бүрийг мөрийн дугаартай нь хэвлэнэ. Цэвэр бол "асуудал олдсонгүй".
"""
import csv
import re
import sys
from collections import defaultdict

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FIELDS = ["name", "email", "age", "country", "role"]


def check(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    problems = []
    emails = defaultdict(list)  # email -> [мөрийн дугаарууд]

    for i, r in enumerate(rows, start=2):   # толгой = 1
        # хоосон талбар
        for field in FIELDS:
            if (r.get(field) or "").strip() == "":
                problems.append(f"Мөр {i}: '{field}' талбар хоосон")

        # и-мэйлийн формат
        email = (r.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            problems.append(f"Мөр {i}: и-мэйлийн формат буруу — {email}")
        if email:
            emails[email.lower()].append(i)

        # насны муж
        age_raw = (r.get("age") or "").strip()
        if age_raw:
            try:
                age = int(age_raw)
                if not (0 < age < 120):
                    problems.append(f"Мөр {i}: age={age} — мужаас гадуур (0<age<120)")
            except ValueError:
                problems.append(f"Мөр {i}: age='{age_raw}' — тоо биш")

    # давхардсан и-мэйл
    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: и-мэйл давхардсан — {email}")

    print(f"Нийт өгөгдлийн мөр: {len(rows)}")
    if problems:
        print(f"Олдсон асуудал: {len(problems)}")
        for p in sorted(problems, key=lambda s: int(re.search(r'\d+', s).group())):
            print(f"  {p}")
        return 1
    else:
        print("Асуудал олдсонгүй — өгөгдөл цэвэр.")
        return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py <файл.csv>")
    sys.exit(check(sys.argv[1]))
