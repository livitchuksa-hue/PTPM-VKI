import logging


class Controller:
    """Класс-контроллер: сквозная бизнес-логика регистрации."""

    def __init__(self, db, validator, user_interface, notifier):
        self.db = db
        self.validator = validator
        self.ui = user_interface
        self.notifier = notifier

    def register(self):
        login, password, password_confirm = self.ui.get_registration_data()

        record = self.db.get_record(login, password, password_confirm)
        if record is None:
            result, message = self.validator.register(login, password, password_confirm)
            self.db.add_record(login, password, password_confirm, result, message)
        else:
            result = record["result"]
            message = record["error_message"]

        status = "успешна" if result else "отклонена"
        detail = message if message else "данные корректны"
        result_str = f"Регистрация {status}: {detail}"
        self.notifier.send_result(result_str)

        logging.info("Итог регистрации для login='%s': %s", login, result_str)
        return result, message
