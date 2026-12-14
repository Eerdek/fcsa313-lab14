#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from datetime import date, datetime

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)   # 2 жилээс өмнө шинэчлэгдсэн бол хуучирсан

JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]

# Орлуулагч (утгагүй) утгууд. "байхгүй"-г буруу үсгээр бичсэнийг бас барихын тулд
# лат.лукалайкийг кирилл рүү хөрвүүлсний дараа шалгана.
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй", "байхгүй", "мэдээлэлбайхгүй"}

# Нүдэнд ижил харагддаг латин → кирилл буулгалт (кодоор барихад л хэрэглэнэ)
_LOOKALIKE = str.maketrans({
    "a": "а", "e": "е", "o": "о", "c": "с", "p": "р", "x": "х", "y": "у", "k": "к",
    "v": "ү",
    "A": "А", "B": "В", "E": "Е", "H": "Н", "K": "К", "M": "М", "O": "О", "P": "Р",
    "C": "С", "T": "Т", "X": "Х", "Y": "У",
})


def _norm(v):
    """Орлуулагч танихын тулд: зай авч, жижиг болгож, лукалайкийг кирилл руу."""
    return v.strip().lower().translate(_LOOKALIKE)


def is_placeholder(v):
    return _norm(v) in PLACEHOLDERS


def _parse_date(v):
    try:
        return datetime.strptime(v.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа ижил мөр (доод нь зөрчил).
       U2: нэг staff_id өөр хүнд (овог/нэр өөр) олгогдсон (доод нь зөрчил)."""
    found = []
    seen = set()
    by_id = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)

        sid = r["staff_id"].strip()
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in by_id and by_id[sid] != person:
            found.append((n, f"U2 ижил staff_id ({sid}) өөр хүнд олгогдсон"))
        else:
            by_id.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
OPTIONAL = ["ext_phone", "room"]


def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. Сонголтот талбар: хоосон бол ЗӨВ, харин
    орлуулагч токен ('0', '-', 'мэдээлэл байхгүй' + лукалайк буруу бичлэг) бол зөрчил.
    Орлуулагч утгыг Validity-д ДАВХАР тоолохгүй (толины тохиролцоо)."""
    found = []
    for n, r in rows:
        for field in REQUIRED:
            if is_placeholder(r.get(field, "")):
                found.append((n, f"C1 {field} хоосон/орлуулагч ('{r.get(field, '')}')"))
        for field in OPTIONAL:
            v = r.get(field, "")
            if v.strip() != "" and is_placeholder(v):   # хоосон биш ч орлуулагч токен
                found.append((n, f"C1 {field} орлуулагч утга ('{v}')"))
    return found


# ------------------------------------------------------------------ Validity
_EMAIL_RE = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+$")
_STAFFID_RE = re.compile(r"^S\d{5}$")
_PHONE_RE = re.compile(r"^\d{4}$")
_ROOM_RE = re.compile(r"^\d{3}[а-яүө]?$")  # 3 орон + заавал бус кирилл жижиг


def check_validity(rows):
    """Формат/муж (утга БАЙГАА үед л). staff_id, email, ext_phone, room, огноонууд."""
    found = []
    for n, r in rows:
        sid = r["staff_id"].strip()
        if sid and not _STAFFID_RE.match(sid):
            found.append((n, f"V1 staff_id формат буруу ('{sid}')"))

        email = r["email"].strip()
        if not is_placeholder(email):
            if "," in email or ";" in email or len(email.split()) > 1:
                found.append((n, f"V2 нэг нүдэнд олон email ('{email}')"))
            elif not _EMAIL_RE.match(email):
                found.append((n, f"V2 email формат буруу ('{email}')"))

        phone = r.get("ext_phone", "").strip()
        if phone and not is_placeholder(phone) and not _PHONE_RE.match(phone):
            found.append((n, f"V3 ext_phone 4 оронтой биш ('{phone}')"))

        room = r.get("room", "").strip()
        if room and not is_placeholder(room) and not _ROOM_RE.match(room):
            found.append((n, f"V4 room формат буруу ('{room}')"))

        hd_raw = r["hire_date"].strip()
        if not is_placeholder(hd_raw):
            hd = _parse_date(hd_raw)
            if hd is None:
                found.append((n, f"V5 hire_date формат буруу ('{hd_raw}')"))
            elif hd > AS_OF:
                found.append((n, f"V5 hire_date as-of огнооноос хойш ('{hd_raw}')"))

        ud_raw = r["updated_at"].strip()
        if not is_placeholder(ud_raw) and _parse_date(ud_raw) is None:
            found.append((n, f"V6 updated_at формат буруу ('{ud_raw}')"))
    return found


# ------------------------------------------------------------------ Consistency
_ALLOWED_NAME_RE = re.compile(r"^[Ѐ-ӿ]+(?:-[Ѐ-ӿ]+)*$")  # кирилл(+зураас)


def check_consistency(rows):
    """Хяналттай жагсаалт (job_title, education) + нэр дэх латин/зай."""
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            v = r[field]
            if is_placeholder(v):
                continue  # хоосон нь Completeness-д тоологдсон
            if v != v.strip() or "  " in v:
                found.append((n, f"C3 {field} илүү зай ('{v}')"))
            elif not _ALLOWED_NAME_RE.match(v):
                # кирилл бус (жишээ нь латин лукалайк) тэмдэгт
                found.append((n, f"C4 {field} кирилл бус тэмдэгт ('{v}')"))

        jt = r["job_title"]
        if not is_placeholder(jt) and jt not in JOB_TITLES:
            found.append((n, f"C1 job_title хяналттай жагсаалтад алга ('{jt}')"))

        ed = r["education"]
        if not is_placeholder(ed) and ed not in EDUCATION:
            found.append((n, f"C2 education хяналттай жагсаалтад алга ('{ed}')"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """units.csv лавлахтай тулгах: unit_id байх ёстой; unit_name яг таарах ёстой."""
    found = []
    for n, r in rows:
        uid = r["unit_id"].strip()
        if is_placeholder(uid):
            continue  # Completeness
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад алга ('{uid}')"))
        elif r["unit_name"].strip() != units[uid]:
            found.append((n, f"A2 unit_name лавлахтай зөрүүтэй ('{r['unit_name']}' != '{units[uid]}')"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """updated_at < 2024-09-01 бол хуучирсан (as-of-оос 2 жилийн өмнө)."""
    found = []
    for n, r in rows:
        ud = _parse_date(r["updated_at"])
        if ud is not None and ud < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ('{r['updated_at'].strip()}')"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    from collections import Counter
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
