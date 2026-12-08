import sys
import os
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.validation import RegistrationValidator, validate_login, validate_password
from src.database import UserDatabase
from src.user_interface import ConsoleUserInterface
from src.notifier import LogNotificationService
from src.controller import Controller


class FakeNotifier:
    """Тестовая заглушка сторонней зависимости: только запоминает сообщения."""

    def __init__(self):
        self.sent = []

    def send_result(self, message: str):
        self.sent.append(message)


def make_db():
    return UserDatabase(db_path=":memory:")


class TestValidationUnit(unittest.TestCase):
    """Юнит-тесты класса вычислений (ЛР1) — без БД и заглушек."""

    def setUp(self):
        self.validator = RegistrationValidator()

    def test_register_valid_user_returns_success(self):
        result, message = self.validator.register("nick_2024", "Пароль1!", "Пароль1!")
        self.assertTrue(result)
        self.assertEqual(message, "")

    def test_register_mismatched_passwords_returns_error(self):
        result, message = self.validator.register("nick_2024", "Пароль1!", "Пароль2!")
        self.assertFalse(result)
        self.assertEqual(message, "Пароль и подтверждение пароля не совпадают")

    def test_register_blacklisted_login_returns_error(self):
        result, message = self.validator.register("admin_user", "Пароль1!", "Пароль1!")
        self.assertFalse(result)
        self.assertIn("запрещенное слово", message)

    def test_validate_login_valid_email(self):
        ok, err = validate_login("ivan.petrov@example.com")
        self.assertTrue(ok)
        self.assertIsNone(err)

    def test_validate_password_too_short(self):
        ok, err = validate_password("Ая1!")
        self.assertFalse(ok)
        self.assertIn("минимум 7 символов", err)


class TestDatabaseUnit(unittest.TestCase):
    """Юнит-тесты класса работы с БД."""

    def setUp(self):
        self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_add_and_get_record(self):
        self.assertTrue(self.db.add_record("user1", "p1", "p1", True, ""))
        record = self.db.get_record("user1", "p1", "p1")
        self.assertIsNotNone(record)
        self.assertTrue(record["result"])
        self.assertEqual(record["error_message"], "")

    def test_get_missing_record_returns_none(self):
        self.assertIsNone(self.db.get_record("nobody", "x", "x"))

    def test_duplicate_record_not_added(self):
        self.db.add_record("user1", "p1", "p1", True, "")
        self.assertFalse(self.db.add_record("user1", "p1", "p1", True, ""))

    def test_delete_record(self):
        self.db.add_record("user1", "p1", "p1", True, "")
        self.assertTrue(self.db.delete_record("user1", "p1", "p1"))
        self.assertIsNone(self.db.get_record("user1", "p1", "p1"))

    def test_delete_missing_record_returns_false(self):
        self.assertFalse(self.db.delete_record("ghost", "x", "x"))

    def test_failed_result_stored_with_error(self):
        self.db.add_record("bad", "p", "p", False, "ошибка валидации")
        record = self.db.get_record("bad", "p", "p")
        self.assertFalse(record["result"])
        self.assertEqual(record["error_message"], "ошибка валидации")


class TestUserInterfaceUnit(unittest.TestCase):
    """Юнит-тест класса взаимодействия с пользователем (заглушка input)."""

    @patch("builtins.input", side_effect=["login5", "Пароль1!", "Пароль1!"])
    def test_console_interface_reads_three_inputs(self, mock_input):
        ui = ConsoleUserInterface()
        data = ui.get_registration_data()
        self.assertEqual(data, ("login5", "Пароль1!", "Пароль1!"))
        self.assertEqual(mock_input.call_count, 3)


class TestNotifierUnit(unittest.TestCase):
    """Юнит-тест класса сторонней зависимости (имитация отправки)."""

    def test_log_notifier_sends_without_error(self):
        notifier = LogNotificationService()
        notifier.send_result("тестовое сообщение")  # не должно падать

    def test_fake_notifier_records_message(self):
        notifier = FakeNotifier()
        notifier.send_result("результат")
        self.assertEqual(notifier.sent, ["результат"])


class TestControllerIntegration(unittest.TestCase):
    """Интеграционные тесты: Controller + реальные БД/валидатор,
    с заглушками для ввода пользователя и сторонней зависимости."""

    def setUp(self):
        self.db = make_db()
        self.notifier = FakeNotifier()
        self.controller = Controller(
            db=self.db,
            validator=RegistrationValidator(),
            user_interface=ConsoleUserInterface(),
            notifier=self.notifier,
        )

    def tearDown(self):
        self.db.close()

    @patch("builtins.input", side_effect=["nick_2024", "Пароль1!", "Пароль1!"])
    def test_integration_new_valid_record_computed_and_saved(self, mock_input):
        result, message = self.controller.register()
        self.assertTrue(result)
        self.assertEqual(message, "")
        record = self.db.get_record("nick_2024", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(record)
        self.assertTrue(record["result"])
        self.assertEqual(len(self.notifier.sent), 1)
        self.assertIn("успешна", self.notifier.sent[0])

    @patch("builtins.input", side_effect=["admin_user", "Пароль1!", "Пароль1!"])
    def test_integration_invalid_data_rejected_and_stored(self, mock_input):
        result, message = self.controller.register()
        self.assertFalse(result)
        self.assertIn("запрещенное слово", message)
        record = self.db.get_record("admin_user", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(record)
        self.assertFalse(record["result"])
        self.assertIn("отклонена", self.notifier.sent[0])

    @patch("builtins.input", side_effect=["nick_2024", "Пароль1!", "Пароль1!"])
    def test_integration_second_call_uses_db_cache(self, mock_input):
        # Первый вызов — запись создаётся в БД
        self.controller.register()
        calls_after_first = mock_input.call_count

        # Второй вызов с теми же данными — результат из БД, input() снова вызван
        with patch("builtins.input", side_effect=["nick_2024", "Пароль1!", "Пароль1!"]):
            result, message = self.controller.register()
        self.assertTrue(result)
        self.assertEqual(message, "")

        # Валидатор не вызывался повторно: проверяем через Mock-обёртку
        mock_validator = Mock(wraps=RegistrationValidator())
        controller2 = Controller(self.db, mock_validator, ConsoleUserInterface(), self.notifier)
        with patch("builtins.input", side_effect=["nick_2024", "Пароль1!", "Пароль1!"]):
            controller2.register()
        mock_validator.register.assert_not_called()
        self.assertEqual(calls_after_first, 3)

    @patch("builtins.input", side_effect=["cached_99", "Пароль2!", "Пароль2!"])
    def test_integration_result_returned_from_db(self, mock_input):
        # Предзаполняем БД вручную — контроллер должен взять результат оттуда
        self.db.add_record("cached_99", "Пароль2!", "Пароль2!", False, "ошибка из БД")
        result, message = self.controller.register()
        self.assertFalse(result)
        self.assertEqual(message, "ошибка из БД")
        self.assertIn("ошибка из БД", self.notifier.sent[0])

    @patch("builtins.input", side_effect=["removed_7", "Пароль3!", "Пароль3!"])
    def test_integration_full_cycle_add_then_delete(self, mock_input):
        self.controller.register()
        self.assertIsNotNone(self.db.get_record("removed_7", "Пароль3!", "Пароль3!"))
        self.assertTrue(self.db.delete_record("removed_7", "Пароль3!", "Пароль3!"))
        self.assertIsNone(self.db.get_record("removed_7", "Пароль3!", "Пароль3!"))


if __name__ == "__main__":
    unittest.main()
