from .validation import RegistrationValidator
from .database import UserDatabase
from .user_interface import ConsoleUserInterface
from .notifier import LogNotificationService
from .controller import Controller


def main():
    db = UserDatabase()
    controller = Controller(
        db=db,
        validator=RegistrationValidator(),
        user_interface=ConsoleUserInterface(),
        notifier=LogNotificationService(),
    )
    try:
        while True:
            controller.register()
    except KeyboardInterrupt:
        print("\nПрограмма завершена пользователем.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
