"""validators.py-ийн тестүүд. Хүлээгдэх утгыг кодоос биш, спецификациас авсан."""
import pytest

from validators import is_valid_email, password_strength


# ---------- is_valid_email ----------

@pytest.mark.parametrize("email", [
    "a@b.co",                  # хамгийн богино хэлбэр
    "user@example.com",
    "first.last@example.com",  # '@'-ийн өмнө цэгтэй
    "user@mail.example.com",   # домэйнд олон цэгтэй
])
def test_valid_email(email):
    assert is_valid_email(email) is True


# Дүрэм 1: '@' яг нэг байх ёстой
@pytest.mark.parametrize("email", ["", "abc", "user.example.com"])
def test_email_without_at_is_invalid(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "a@@b.co",
    "a@b@c.co",
    "@a@b.co",
    "a@b.co@",
])
def test_email_with_multiple_at_is_invalid(email):
    assert is_valid_email(email) is False


# Дүрэм 2: '@'-ийн дараах хэсэгт дор хаяж нэг '.' байх ёстой
@pytest.mark.parametrize("email", [
    "a@b",
    "user@localhost",
    "a@",                 # домэйн хоосон
    "first.last@domain",  # цэг зөвхөн '@'-ийн өмнө байна
])
def test_email_domain_without_dot_is_invalid(email):
    assert is_valid_email(email) is False


# Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
@pytest.mark.parametrize("email", ["@b.co", "@example.com"])
def test_email_with_empty_local_part_is_invalid(email):
    assert is_valid_email(email) is False


def test_email_only_at_is_invalid():
    # Дүрэм 2 ба 3-ыг зэрэг зөрчинө
    assert is_valid_email("@") is False


# Дүрэм 4: test.com домэйныг хүлээж авахгүй
@pytest.mark.parametrize("email", ["a@test.com", "user.name@test.com"])
def test_email_test_com_domain_is_rejected(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "a@mytest.com",
    "a@test.co",
    "a@test.com.mn",
    "test.com@example.com",  # test.com нь домэйн биш, '@'-ийн өмнө байна
])
def test_email_similar_to_test_com_is_accepted(email):
    assert is_valid_email(email) is True


# ТОДОРХОЙГҮЙ: эдгээр нь бодит имэйл хаяг биш ч спецификацийн 4 дүрмийг
# үгчлэн авбал бүгдийг хангана. Тиймээс True гэж хүлээв.
@pytest.mark.parametrize("email", [
    "a@.",       # домэйн зөвхөн цэг
    "a@.co",     # домэйн цэгээр эхэлсэн
    "a@b.",      # домэйн цэгээр төгссөн
    "a b@c.co",  # хоосон зайтай
])
def test_email_literal_spec_reading(email):
    assert is_valid_email(email) is True


# ТОДОРХОЙГҮЙ: том үсэг болон дэд домэйн test.com-ийн хоригт орох эсэхийг
# спецификаци хэлээгүй. Шийдвэр гармагц skip-ийг авч, хүлээгдэх утгыг бичнэ.
@pytest.mark.skip(reason="Спецификаци тодорхойгүй: test.com-ийн том үсэг, дэд домэйн")
@pytest.mark.parametrize("email", ["a@TEST.COM", "a@sub.test.com"])
def test_email_test_com_variants(email):
    assert is_valid_email(email) is False


# ТОДОРХОЙГҮЙ: str биш оролтын талаар спецификаци юу ч хэлээгүй.
# Энд кодын одоогийн зан төлөвийг (TypeError) тэмдэглэв.
@pytest.mark.parametrize("value", [None, 123])
def test_email_non_string_raises_type_error(value):
    with pytest.raises(TypeError):
        is_valid_email(value)


# ---------- password_strength ----------

@pytest.mark.parametrize("pw", [
    "",
    "a",
    "abc123",
    "abcde12",  # 7 тэмдэгт, тоо ба үсэгтэй ч богино
    "1234567",
    "abcdefg",
])
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


# Зааг утга: 7 / 8 / 9 тэмдэгт, бүгд тоо ба үсэгтэй
@pytest.mark.parametrize("length, expected", [
    (7, "weak"),
    (8, "strong"),
    (9, "strong"),
])
def test_password_length_boundary(length, expected):
    pw = "a" * (length - 1) + "1"
    assert password_strength(pw) == expected


@pytest.mark.parametrize("pw", [
    "12345678",  # үсэг дутуу
    "abcdefgh",  # тоо дутуу
    "ABCDEFGH",
    # ТОДОРХОЙГҮЙ: "тоо ЭСВЭЛ үсэг дутуу" нь хоёулаа дутуу тохиолдлыг
    # шууд нэрлээгүй. 'strong' биш, урт >= 8 тул 'medium' гэж ойлгов.
    "!@#$%^&*",
    " " * 8,
])
def test_password_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", [
    "abcdefg1",  # яг 8 тэмдэгт, нэг тоо
    "1234567a",  # яг 8 тэмдэгт, нэг үсэг
    "ABCDEFG1",
    "a1!!!!!!",
    "abc123!@#",
    "a1" * 50,
])
def test_password_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"


def test_password_cyrillic_letters_count_as_letters():
    # ТОДОРХОЙГҮЙ: "үсэг" нь зөвхөн латин эсэхийг заагаагүй.
    # Кирилл үсгийг мөн үсэг гэж үзэв.
    assert password_strength("нууцүг12") == "strong"


# ТОДОРХОЙГҮЙ: str биш оролт. Кодын одоогийн зан төлөвийг тэмдэглэв.
@pytest.mark.parametrize("value", [None, 12345678])
def test_password_non_string_raises_type_error(value):
    with pytest.raises(TypeError):
        password_strength(value)
