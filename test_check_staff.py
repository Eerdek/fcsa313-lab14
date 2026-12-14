"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_uniqueness, check_completeness, check_validity,
    check_consistency, check_accuracy, check_timeliness, k_anonymity,
)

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

# ---------------- Uniqueness U2 ----------------
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(staff_id="S10001", lastname="Бат"),
                   row(staff_id="S10001", lastname="Сүх", firstname="Дорж"))
    assert 3 in [n for n, _ in check_uniqueness(rows)]


def test_u2_same_id_same_person_is_clean():
    # ижил ID, ижил хүн (яг ижил мөр биш, email өөр) → U2 биш
    rows = rows_of(row(staff_id="S10001"), row(staff_id="S10001", email="x.b@example.edu"))
    assert [why for _, why in check_uniqueness(rows) if why.startswith("U2")] == []


# ---------------- Completeness ----------------
def test_completeness_empty_required_is_found():
    rows = rows_of(row(email=""))
    assert [n for n, _ in check_completeness(rows)] == [2]


def test_completeness_placeholder_in_optional_is_found():
    rows = rows_of(row(room="-"), row(ext_phone="0"))
    found = [n for n, _ in check_completeness(rows)]
    assert found == [2, 3]


def test_completeness_clean_row_not_flagged():
    assert check_completeness(rows_of(row())) == []


def test_completeness_empty_optional_is_ok():
    # сонголтот талбар ХООСОН бол зөрчил биш
    assert check_completeness(rows_of(row(room="", ext_phone=""))) == []


# ---------------- Validity ----------------
def test_validity_bad_email_is_found():
    rows = rows_of(row(email="bold@examplecom"))   # @-ийн дараа цэг алга
    assert [n for n, _ in check_validity(rows)] == [2]


def test_validity_future_hire_date_is_found():
    rows = rows_of(row(hire_date="2030-01-01"))
    assert [n for n, _ in check_validity(rows)] == [2]


def test_validity_clean_row_not_flagged():
    assert check_validity(rows_of(row())) == []


# ---------------- Consistency ----------------
def test_consistency_education_out_of_list_is_found():
    rows = rows_of(row(education="MSc"))
    assert [n for n, _ in check_consistency(rows)] == [2]


def test_consistency_latin_lookalike_in_name_is_found():
    rows = rows_of(row(firstname="Эpдэнэ"))   # латин 'p'
    assert [n for n, _ in check_consistency(rows)] == [2]


def test_consistency_clean_row_not_flagged():
    assert check_consistency(rows_of(row())) == []


# ---------------- Accuracy ----------------
def test_accuracy_unknown_unit_is_found():
    rows = rows_of(row(unit_id="U99", unit_name="Үл мэдэгдэх"))
    assert [n for n, _ in check_accuracy(rows, UNITS)] == [2]


def test_accuracy_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_id="U01", unit_name="Буруу нэр"))
    assert [n for n, _ in check_accuracy(rows, UNITS)] == [2]


def test_accuracy_clean_row_not_flagged():
    rows = rows_of(row(unit_id="U01", unit_name="Компьютерийн ухааны тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ---------------- Timeliness ----------------
def test_timeliness_stale_is_found():
    rows = rows_of(row(updated_at="2020-01-01"))
    assert [n for n, _ in check_timeliness(rows)] == [2]


def test_timeliness_boundary_2024_09_01_is_clean():
    # яг зааг: 2024-09-01 → хуучирсан БИШ
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_timeliness_boundary_day_before_is_stale():
    assert [n for n, _ in check_timeliness(rows_of(row(updated_at="2024-08-31")))] == [2]


# ---------------- k-anonymity ----------------
def test_k_anonymity_unique_combo_flagged():
    rows = rows_of(row(unit_id="U01", job_title="Багш", education="Магистр"),
                   row(unit_id="U01", job_title="Багш", education="Магистр"),
                   row(unit_id="U02", job_title="Профессор", education="Доктор"))
    assert k_anonymity(rows) == [4]   # 3 дахь (мөр 4) ганцаараа
