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
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

# kirill usegtei adilhan haragddag latin useg: "байхгvй" -> "байхгүй"
LOOKALIKE = str.maketrans("aeopcxyvATEOPCXHBMKY", "аеорсхуүАТЕОРСХНВМКУ")
CYR_NAME = re.compile(r"[А-Яа-яЁёӨөҮү]+(-[А-Яа-яЁёӨөҮү]+)*")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")


def is_missing(value):
    """Hooson, zai, '-', '0', 'мэдээлэл байхгүй' (latin useg holildson ch) bol True."""
    return (value or "").strip().lower().translate(LOOKALIKE) in PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD, bodit ognoo bol date, ugui bol None."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owner = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        if is_missing(r["staff_id"]):
            continue
        # zai, latin useg zuruuteig ugui hun gej toolohgui
        name = tuple(r[c].strip().translate(LOOKALIKE) for c in ("lastname", "firstname"))
        if owner.setdefault(r["staff_id"], name) != name:
            found.append((n, f"U2 {r['staff_id']} өөр хүнд олгогдсон"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for col, val in r.items():
            if is_missing(val):
                code = "C1 заавал талбар" if col in REQUIRED else "C2 заавал биш талбар"
                found.append((n, f"{code} {col} утгагүй: {val!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        if not is_missing(r["staff_id"]) and not re.fullmatch(r"S[0-9]{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат: {r['staff_id']!r}"))
        email = r["email"]
        if not is_missing(email):
            parts = [p for p in re.split(r"[;,\s]+", email) if "@" in p]
            if len(parts) > 1:
                found.append((n, f"V2 нэг нүдэнд олон email: {email!r}"))
            elif not EMAIL.fullmatch(email):
                found.append((n, f"V3 email формат: {email!r}"))
        for col in ("hire_date", "updated_at"):
            if not is_missing(r[col]) and parse_date(r[col]) is None:
                found.append((n, f"V4 {col} огноо биш: {r[col]!r}"))
        hired = parse_date(r["hire_date"])
        if hired and hired > AS_OF:
            found.append((n, f"V5 hire_date as-of-оос хойш: {r['hire_date']}"))
        if not is_missing(r["ext_phone"]) and not re.fullmatch(r"[0-9]{4}", r["ext_phone"]):
            found.append((n, f"V6 ext_phone формат: {r['ext_phone']!r}"))
        if not is_missing(r["room"]) and not re.fullmatch(r"[0-9]{3}[а-яёөү]?", r["room"]):
            found.append((n, f"V7 room формат: {r['room']!r}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            val = r[col]
            if is_missing(val):
                continue
            if re.search(r"\s", val):
                found.append((n, f"S2 {col} илүү зай: {val!r}"))
            if not CYR_NAME.fullmatch("".join(val.split())):
                found.append((n, f"S1 {col} кирилл биш тэмдэгт: {val!r}"))
        if not is_missing(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"S3 education жагсаалтад байхгүй: {r['education']!r}"))
        if not is_missing(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S4 job_title жагсаалтад байхгүй: {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        if is_missing(r["unit_id"]):
            continue
        if r["unit_id"] not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй: {r['unit_id']!r}"))
        elif not is_missing(r["unit_name"]) and r["unit_name"] != units[r["unit_id"]]:
            found.append((n, f"A2 {r['unit_id']} = {units[r['unit_id']]}, файлд: {r['unit_name']}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated and updated < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан: {r['updated_at']}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    groups = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if groups[tuple(r[c] for c in qi)] == 1]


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
