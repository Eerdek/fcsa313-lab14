"""
Ажил 2 — AI (Claude)-аар бичүүлсэн нэгжийн тестүүд.
Спецификаци + кодыг БҮТНЭЭР өгсөн; тестүүдийг docstring дахь СПЕЦИФИКАЦИЙН дагуу
бичсэн (кодын одоогийн зан төлөврөөр биш). Тиймээс код спекээс зөрсөн газруудад
энэ багц УНАНА — тэр нь зорилго (зөрүүг илрүүлэх).
"""
import pytest
from validators import is_valid_email, password_strength


# =====================================================================
# is_valid_email — СПЕЦИФИКАЦИ:
#   1. '@' яг нэг;  2. '@'-ийн дараа дор хаяж нэг '.';
#   3. '@'-ийн өмнөх хэсэг хоосон биш;  4. test.com домэйныг хүлээж авахгүй.
# =====================================================================

@pytest.mark.parametrize("email", [
    "bold.b@example.edu",
    "a@b.co",
    "user.name@sub.domain.org",
])
def test_email_valid_accepted(email):
    assert is_valid_email(email) is True


def test_email_no_at_rejected():          # дүрэм 1 (@ байхгүй)
    assert is_valid_email("bold.bexample.edu") is False


def test_email_two_at_rejected():         # дүрэм 1 (@ олон) — КОД ЗӨРНӨ
    assert is_valid_email("a@@b.co") is False


def test_email_no_dot_after_at_rejected():  # дүрэм 2 — КОД ЗӨРНӨ
    assert is_valid_email("bold@examplecom") is False


def test_email_empty_local_rejected():    # дүрэм 3 — КОД ЗӨРНӨ
    assert is_valid_email("@example.edu") is False


def test_email_testcom_rejected():        # дүрэм 4
    assert is_valid_email("admin@test.com") is False


# --- Эргэлзээтэй (спецификаци тодорхойгүй) кейсүүд: шийдвэртэйгээр ---
# Шийдвэр: спек дүрэм 2 нь "@-ийн дараа дор хаяж нэг цэг" гэснийг хангаж байгаа тул
# домэйн шошго хоосон байхыг тусад нь хориглоогүй → спекийн дагуу ХҮЛЭЭЖ АВНА.
def test_email_empty_domain_label_decision_accept():
    assert is_valid_email("a@.com") is True

# Шийдвэр: спек test.com-г ЖИЖИГ үсгээр бичсэн, домэйны том/жижгийг хэвийн болгохыг
# заагаагүй тул дүрэм 4-ийг ЛИТЕРАЛ гэж үзэв → "TEST.COM"-г хүлээж авна.
def test_email_testcom_uppercase_decision_accept():
    assert is_valid_email("admin@TEST.COM") is True


# =====================================================================
# password_strength — СПЕЦИФИКАЦИ:
#   weak:   урт < 8
#   medium: урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
#   strong: урт >= 8, дор хаяж нэг тоо БА нэг үсэг
# =====================================================================

@pytest.mark.parametrize("pw", ["", "a1", "short1a"])  # урт < 8
def test_password_weak(pw):
    assert password_strength(pw) == "weak"


def test_password_medium_only_letters():   # 8+, тоо дутуу
    assert password_strength("abcdefgh") == "medium"


def test_password_medium_only_digits():    # 8+, үсэг дутуу
    assert password_strength("12345678") == "medium"


@pytest.mark.parametrize("pw", ["abcd1234", "Password1", "a1b2c3d4"])  # 8+, тоо БА үсэг
def test_password_strong(pw):
    assert password_strength(pw) == "strong"


def test_password_boundary_len8_medium():  # яг 8, зөвхөн үсэг → medium (зааг)
    assert password_strength("abcdefgh") == "medium"


def test_password_boundary_len7_weak():    # яг 7 → weak (зааг)
    assert password_strength("abc123x") == "weak"
