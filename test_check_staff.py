"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency, check_timeliness,
                         check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    """[(2, "V3 ...")] -> [(2, "V3")]"""
    return [(n, why.split()[0]) for n, why in found]


# ---------- Uniqueness: U2
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(firstname="Сүх"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_with_extra_space_is_not_u2():
    rows = rows_of(row(), row(firstname="Болд "))
    assert check_uniqueness(rows) == []


# ---------- Completeness
@pytest.mark.parametrize("value", ["", " ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_completeness_placeholder_is_found(value):
    # suuliin utga latin "v"-tei
    assert codes(check_completeness(rows_of(row(room=value)))) == [(2, "C2")]


def test_completeness_required_field_is_c1():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


@pytest.mark.parametrize("kw", [{}, {"ext_phone": "0000"}, {"lastname": "Бат-Эрдэнэ"}])
def test_completeness_clean_row(kw):
    assert check_completeness(rows_of(row(**kw))) == []


# ---------- Validity
@pytest.mark.parametrize("kw, code", [
    ({"staff_id": "S1234"}, "V1"),
    ({"email": "a@example.edu; b@example.edu"}, "V2"),
    ({"email": "a@example.edu b@example.edu"}, "V2"),
    ({"email": "a@example"}, "V3"),
    ({"email": "a@@example.edu"}, "V3"),
    ({"email": "a@example.edu."}, "V3"),
    ({"hire_date": "2019/03/15"}, "V4"),
    ({"hire_date": "2026-13-01"}, "V4"),
    ({"updated_at": "2026-02-30"}, "V4"),
    ({"hire_date": "2026-09-02"}, "V5"),
    ({"ext_phone": "123"}, "V6"),
    ({"room": "30"}, "V7"),
    ({"room": "304А"}, "V7"),
    ({"room": "321a"}, "V7"),  # latin a
])
def test_validity_violation_is_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [
    {}, {"hire_date": "2026-09-01"}, {"room": "321а"}, {"room": "321ү"},
    {"email": ""}, {"ext_phone": "0"}, {"room": "-"},  # utgagui bol Completeness, Validity bish
])
def test_validity_clean_row(kw):
    assert check_validity(rows_of(row(**kw))) == []


# ---------- Consistency
@pytest.mark.parametrize("kw, code", [
    ({"firstname": "Бoлд"}, "S1"),  # latin o
    ({"lastname": "Бат "}, "S2"),
    ({"lastname": " Бат"}, "S2"),
    ({"lastname": "Бат  Эрдэнэ"}, "S2"),
    ({"education": "Master"}, "S3"),
    ({"education": "магистр"}, "S3"),
    ({"education": "Магистр "}, "S3"),
    ({"job_title": "багш"}, "S4"),
])
def test_consistency_violation_is_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [{}, {"lastname": "Бат-Эрдэнэ"}, {"firstname": "Өлзий"}, {"firstname": "Үүрээ"}])
def test_consistency_clean_row(kw):
    assert check_consistency(rows_of(row(**kw))) == []


# ---------- Accuracy
def test_accuracy_unknown_unit_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_accuracy_wrong_unit_name_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U02")), UNITS)) == [(2, "A2")]


def test_accuracy_clean_row():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ---------- Timeliness
def test_timeliness_day_before_limit_is_found():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


@pytest.mark.parametrize("value", ["2024-09-01", "2026-03-01"])
def test_timeliness_limit_and_fresh_are_clean(value):
    assert check_timeliness(rows_of(row(updated_at=value))) == []


# ---------- k-anonymity
def test_k_anonymity_returns_only_unique_combinations():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]
