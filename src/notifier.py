from abc import ABC, abstractmethod
import logging


class NotificationService(ABC):
    """Абстрактный интерфейс сторонней зависимости (email-сервер и т.п.)."""

    @abstractmethod
    def send_result(self, message: str):
        """Отправляет строку-результат стороннему процессу."""
        pass


class LogNotificationService(NotificationService):
    """Имитация отправки данных на внешний сервер: результат только логируется."""

    def send_result(self, message: str):
        logging.info("[STUB] Отправка результата сторонней зависимости: %s", message)
        print(f"[Уведомление] {message}")
