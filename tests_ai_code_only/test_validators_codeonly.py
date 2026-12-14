"""
Ажил 2 — ХАРЬЦУУЛАЛТЫН ТУРШИЛТ: AI-д ЗӨВХӨН КОДЫГ (docstring/спекгүй) өгч
бичүүлсэн тестүүд. AI спекийг мэдэхгүй тул кодын ОДООГИЙН зан төлөвийг "зөв" гэж
үзнэ — тиймээс бүх тест ногоон, зөрүүг ОЛОХГҮЙ.

АНХААР: энэ файлыг validators.py-гийн ЗАСВАРЫН ӨМНӨХ (Starter) хувилбар дээр
ажиллуулж `results/pytest-ai-code-only.txt`-д хадгалсан. Ажил 2б-ийн засварын дараа
код спекийн дагуу зөв болсон тул эдгээрийн зарим нь (одоогийн зан төлөвт тулгуурласан
гурав) зориуд зөрүүг тусгахгүй үлдсэнээ харуулна. pyproject.toml-ийн testpaths-д
энэ хавтас ОРООГҮЙ тул эцсийн `pytest` үүнийг ажиллуулахгүй.
"""
from validators import is_valid_email, password_strength


# Кодоос дүгнэсэн: код зөвхөн "@ байгаа эсэх" ба "@test.com-оор төгсөх эсэх"-ийг
# шалгадаг гэж AI "ойлгосон" тул дараах кейсүүдийг ЗӨВ гэж бичив.
def test_has_at_is_valid():
    assert is_valid_email("anything@domain") is True   # код: цэг шаардахгүй


def test_two_at_is_valid_per_code():
    assert is_valid_email("a@@b.co") is True            # код: @ тоог шалгахгүй


def test_empty_local_is_valid_per_code():
    assert is_valid_email("@domain.com") is True        # код: @-ийн өмнөхийг шалгахгүй


def test_testcom_rejected():
    assert is_valid_email("x@test.com") is False


def test_password_weak():
    assert password_strength("abc") == "weak"


def test_password_strong():
    assert password_strength("abc12345") == "strong"


def test_password_medium():
    assert password_strength("abcdefgh") == "medium"
