# Ажил 2: кодоос нэгжийн тест

- AI: Claude (Anthropic), Claude Code-ын хоёр тусдаа шинэ subagent, загвар claude-opus-5-5
- Огноо: 2026-12-16
- Хоёр агент бие биеийн хариуг хараагүй. Тестийг ажиллуулахаас өмнө өөрчлөөгүй.

# А. Спецификаци ба код (tests_ai/)

## Prompt

````
Ямар ч хэрэгсэл (tool) бүү ашигла, файл бүү унш, юу ч ажиллуулж үзэхгүй. Зөвхөн доорх текстэд тулгуурлан хариул. Хариултаа бүтнээр нь буцаа, товчлохгүй.

Доорх Python модульд pytest тестүүд бич. Docstring нь СПЕЦИФИКАЦИ, код нь хэрэгжүүлэлт. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич. Зааг утга, алдааны зам, parametrize ашигла. Спецификаци тодорхойгүй тохиолдлыг тестэд comment-оор тэмдэглэ. Тестийн файлыг нэг python код блокоор өг (файл: tests_ai/test_validators.py), дараа нь олсон зөрүүгээ жагсаа.

validators.py:

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

## AI-ийн түүхий гаралт

Тестийг ажиллуулж үзээгүй. Доорх "унана / давна" гэсэн бүхэн кодыг уншиж гаргасан таамаг.

## Тестийн файл: `tests_ai/test_validators.py`

```python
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
```

## Олсон зөрүү

Гурван зөрүү бүгд `is_valid_email`-д байна.

| # | Спецификаци | Код юу хийдэг | Жишээ | Хүлээгдэх | Код буцаах |
|---|---|---|---|---|---|
| 1 | Дүрэм 1: '@' яг нэг | Зөвхөн '@' байгаа эсэхийг шалгана, тоолохгүй | `a@@b.co`, `a@b@c.co` | False | True |
| 2 | Дүрэм 2: '@'-ийн дараа '.' байх | Огт шалгахгүй | `a@b`, `user@localhost`, `a@` | False | True |
| 3 | Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш | Огт шалгахгүй | `@b.co` | False | True |

- **Дүрэм 4 (test.com):** `a@test.com` мэт энгийн тохиолдолд зөв хэрэгжсэн.
- **`password_strength`:** спецификациас зөрсөн зүйл олдсонгүй.

## Хүлээгдэх үр дүн

Нийт 55 тохиолдлоос 11 нь унаж, 42 нь давж, 2 нь алгасагдана гэж тооцов. Унах тестүүд:
- `test_email_with_multiple_at_is_invalid`: 4
- `test_email_domain_without_dot_is_invalid`: 4
- `test_email_with_empty_local_part_is_invalid`: 2
- `test_email_only_at_is_invalid`: 1

Эдгээр нь тестийн алдаа биш, кодын алдааг илрүүлж байгаа хэрэг.

## Спецификацийн тодорхойгүй цэгүүд

1. `a@TEST.COM` болон `a@sub.test.com` хоригт орох эсэх. Код одоо хоёуланд нь True буцаана. Тестийг skip хийсэн. Доторх `is False` нь түр таамаг тул шийдвэр гарсны дараа нягтална.
2. `a@.`, `a@.co`, `a@b.`, `a b@c.co` зэрэг хэлбэр. Дүрмийг үгчлэн авч True гэж хүлээсэн.
3. Тоо ба үсэг хоёулаа дутуу нууц үг (`!@#$%^&*`). `medium` гэж ойлгосон.
4. "Үсэг" гэдэгт кирилл орох эсэх. Орно гэж үзсэн.
5. `None` болон тоон оролт. Спецификацид байхгүй тул кодын одоогийн `TypeError`-ыг тэмдэглэсэн. Энэ нь шаардлага биш.

## Ажиллуулах

`validators.py` төслийн үндсэн хавтсанд байгаа гэж таамаглаж `from validators import ...` гэж бичсэн. Тэр хавтаснаас `python -m pytest tests_ai/test_validators.py -v` гэж ажиллуулна. Модуль өөр газар байвал import мөрийг засна.

# Б. Зөвхөн код (tests_ai_code_only/)

## Prompt

````
Ямар ч хэрэгсэл (tool) бүү ашигла, файл бүү унш, юу ч ажиллуулж үзэхгүй. Зөвхөн доорх текстэд тулгуурлан хариул. Хариултаа бүтнээр нь буцаа, товчлохгүй.

Доорх Python модульд pytest тестүүд бич. Зааг утга, алдааны зам, parametrize ашигла. Тестийн файлыг нэг python код блокоор өг (файл: tests_ai_code_only/test_validators.py).

validators.py:

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

## AI-ийн түүхий гаралт

Файл: tests_ai_code_only/test_validators.py

```python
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
```

Тайлбар:

- Эдгээр тестийг ажиллуулж шалгаагүй. Хүлээгдэж буй үр дүнг зөвхөн өгсөн кодыг уншиж гаргасан.
- `from validators import ...` ажиллахын тулд `validators.py` импортын замд байх ёстой. Жишээ нь төслийн үндсэн хавтаст байвал тэндээс `python -m pytest tests_ai_code_only/test_validators.py` гэж ажиллуулна. Өөр хавтаст байвал импортын мөрийг тааруулна.
- Шаардлагын баримт өгөөгүй тул тестүүд код одоо юу хийдгийг шалгана, юу хийх ёстойг биш. Иймээс тест бүгд давсан ч код зөв гэсэн баталгаа болохгүй.

Код дотор алдаа байж болзошгүй, шаардлагатай тулгах газрууд:

1. `is_valid_email` нь `"@"`, `"user@"`, `"@example.com"`, `"a@b@example.com"` болон зайтай хаягийг зөв гэж үздэг.
2. `@test.com` домэйны хориг том жижиг үсэг ялгадаг. `"user@TEST.COM"` болон төгсгөлдөө зайтай `"user@test.com "` хоригийг тойрч гардаг.
3. `@test.com` домэйныг яагаад хориглодог нь кодоос тодорхойгүй.
4. `password_strength` нь 8 хоосон зайг `"medium"` гэж үнэлдэг. Тусгай тэмдэгт болон том жижиг үсгийн холимгийг тооцдоггүй.
5. Мөр биш утга (`None`, тоо) өгөхөд тусгай шалгалтгүй тул Python-ы `TypeError` гардаг.

1 ба 2-ын зан төлөвийг `test_email_current_behavior_accepts_malformed` тестэд тусад нь бүлэглэсэн. Шаардлагаар эдгээр хаяг буруу байх ёстой бол тухайн тестийн хүлээгдэж буй утгыг `False` болгоно. Тэгвэл тест унаж, кодын алдааг илрүүлнэ.
