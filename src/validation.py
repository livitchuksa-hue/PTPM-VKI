import re
import logging

log_format = "%(asctime)s | [%(levelname)-7s] | %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"
logging.basicConfig(level=logging.INFO, format=log_format, datefmt=date_format)


BLACKLIST_LOGINS = {
    "admin", "root", "user", "test", "guest",
    "administrator", "moderator", "support", "sysadmin", "qwerty"
}


PHONE_PATTERN = r"^\+\d-\d{3}-\d{3}-\d{4}$"
EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
LOGIN_PATTERN = r"^[A-Za-z0-9_]{5,}$"
PASSWORD_ALLOWED = r"[а-яА-Я\d!@#$%^&*()_\-+=\[\]{};:'\",.<>/?\\|`~]"


def mask_password(password: str) -> str:
    if not password:
        return "<empty>"

    h = 0
    for i, ch in enumerate(password):
        h = (h * 131 + ord(ch) + i) & 0xFFFFFFFF
    return f"<hidden:{h:08x}>"


def validate_login(login: str):
    if login is None or login == "":
        return False, "Логин не может быть пустым"

    login_lower = login.lower()

    for banned_word in BLACKLIST_LOGINS:
        if banned_word in login_lower:
            return False, f"Логин содержит запрещенное слово: '{banned_word}'"

    if login.startswith("+"):
        if not re.fullmatch(PHONE_PATTERN, login):
            return False, "Неверный формат телефона (ожидается +x-xxx-xxx-xxxx)"
        return True, None

    if "@" in login:
        if not re.fullmatch(EMAIL_PATTERN, login):
            return False, "Неверный формат email"
        return True, None

    if not re.fullmatch(LOGIN_PATTERN, login):
        if len(login) < 5:
            return False, "Логин должен содержать минимум 5 символов"
        if not re.fullmatch(r"^[A-Za-z0-9_]+$", login):
            return False, "Логин может содержать только латиницу, цифры и _"
        return False, "Неверный формат логина"

    return True, None


def validate_password(password: str):
    if password is None or password == "":
        return False, "Пароль не может быть пустым"

    if len(password) < 7:
        return False, "Пароль должен содержать минимум 7 символов"

    if not re.search(r"[а-я]", password):
        return False, "Пароль должен содержать минимум одну строчную букву кириллицы"

    if not re.search(r"[А-Я]", password):
        return False, "Пароль должен содержать минимум одну заглавную букву кириллицы"

    if not re.search(r"\d", password):
        return False, "Пароль должен содержать минимум одну цифру"

    if not re.search(r"[!@#$%^&*()_\-+=\[\]{};:'\",.<>/?\\|`~]", password):
        return False, "Пароль должен содержать минимум один спецсимвол"

    if not re.fullmatch(PASSWORD_ALLOWED + "+", password):
        return False, "Пароль содержит недопустимые символы (разрешены только кириллица, цифры и спецсимволы)"

    return True, None


def register_user(login: str, password: str, password_confirm: str):
    logging.info(
        "Запрос регистрации: login='%s', password=%s, password_confirm=%s",
        login, mask_password(password), mask_password(password_confirm)
    )

    try:
        ok, err = validate_login(login)
        if not ok:
            logging.error("Регистрация отклонена: %s", err)
            return False, err

        ok, err = validate_password(password)
        if not ok:
            logging.error("Регистрация отклонена: %s", err)
            return False, err

        if password != password_confirm:
            err = "Пароль и подтверждение пароля не совпадают"
            logging.error("Регистрация отклонена: %s", err)
            return False, err

        logging.info("Регистрация успешна: login='%s', password=%s", login, mask_password(password))
        return True, ""

    except Exception as ex:
        logging.error("Исключение при регистрации: %s", ex)
        logging.exception("Трассировка стека:")
        return False, f"Внутренняя ошибка: {ex}"


class RegistrationValidator:
    """Класс вычислений/валидации (ЛР1): один метод проверки регистрации."""

    def register(self, login: str, password: str, password_confirm: str):
        return register_user(login, password, password_confirm)
