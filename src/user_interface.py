from abc import ABC, abstractmethod


class UserInterface(ABC):
    """Абстрактный интерфейс взаимодействия с пользователем."""

    @abstractmethod
    def get_registration_data(self):
        """Возвращает кортеж (login, password, password_confirm)."""
        pass


class ConsoleUserInterface(UserInterface):
    """Реализация интерфейса через консольный ввод input()."""

    def get_registration_data(self):
        login = input("Логин: ")
        password = input("Пароль: ")
        password_confirm = input("Подтверждение пароля: ")
        return login, password, password_confirm
