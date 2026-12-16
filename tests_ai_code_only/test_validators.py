import pytest

from validators import is_valid_email, password_strength


# ---------- is_valid_email ----------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "first.last@example.mn",
        "user+tag@example.com",
        "user@sub.example.com",
    ],
)
def test_email_with_at_sign_is_valid(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",
        " ",
        "user",
        "user.example.com",
        "test.com",
    ],
)
def test_email_without_at_sign_is_invalid(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "first.last@test.com",
        "@test.com",
        "a@b@test.com",
    ],
)
def test_email_with_blocked_domain_is_invalid(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.co",
        "user@test.com.mn",
        "user@mytest.com",
        "user@sub.test.com",
        "user@test.org",
        "user@test.com@example.com",
    ],
)
def test_email_similar_to_blocked_domain_is_valid(email):
    assert is_valid_email(email) is True


# Кодын одоогийн зан төлөвийг тогтоосон тестүүд.
# Эдгээр нь зөв шаардлага гэсэн үг биш.
@pytest.mark.parametrize(
    "email",
    [
        "@",
        "user@",
        "@example.com",
        "a@b@example.com",
        "us er@example.com",
        "user@TEST.COM",
        "user@test.com ",
    ],
)
def test_email_current_behavior_accepts_malformed(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize("value", [None, 123, 1.5, True])
def test_email_non_string_raises_type_error(value):
    with pytest.raises(TypeError):
        is_valid_email(value)


# ---------- password_strength ----------

@pytest.mark.parametrize(
    "pw",
    [
        "",
        "a",
        "1",
        "abcdefg",
        "1234567",
        "abc1234",
        "!@#$%^&",
    ],
)
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw, expected",
    [
        ("abcde1", "weak"),       # 6 тэмдэгт
        ("abcdef1", "weak"),      # 7 тэмдэгт
        ("abcdefg1", "strong"),   # 8 тэмдэгт
        ("abcdefgh1", "strong"),  # 9 тэмдэгт
    ],
)
def test_password_length_boundary_with_letters_and_digits(pw, expected):
    assert password_strength(pw) == expected


@pytest.mark.parametrize(
    "length, expected",
    [
        (0, "weak"),
        (7, "weak"),
        (8, "medium"),
        (9, "medium"),
        (1000, "medium"),
    ],
)
def test_password_length_boundary_letters_only(length, expected):
    assert password_strength("a" * length) == expected


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",
        "ABCDEFGH",
        "12345678",
        "!@#$%^&*",
        "        ",
        "abcdefg!",
        "1234567!",
    ],
)
def test_password_missing_letter_or_digit_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "abcd1234",
        "1234abcd",
        "ABCD1234",
        "aaaaaaa1",
        "1111111a",
        "a1!!!!!!",
        "pass word1",
        "a1" * 500,
    ],
)
def test_password_with_letter_and_digit_is_strong(pw):
    assert password_strength(pw) == "strong"


@pytest.mark.parametrize(
    "pw, expected",
    [
        ("нууцүг1", "weak"),
        ("нууцүгүг", "medium"),
        ("нууцүг12", "strong"),
    ],
)
def test_password_cyrillic_letters(pw, expected):
    assert password_strength(pw) == expected


@pytest.mark.parametrize("value", [None, 12345678, 1.5, True])
def test_password_non_string_raises_type_error(value):
    with pytest.raises(TypeError):
        password_strength(value)
