from django.core.management.base import BaseCommand

from apps.accounts.models import User, UserRole


class Command(BaseCommand):
    help = "Создает суперпользователя admin с паролем admin123"

    def add_arguments(self, parser) -> None:
        parser.add_argument("--username", type=str, default="admin", help="Имя пользователя (по умолчанию: admin)")
        parser.add_argument(
            "--email", type=str, default="admin@example.com", help="Email (по умолчанию: admin@example.com)"
        )
        parser.add_argument("--password", type=str, default="admin123", help="Пароль (по умолчанию: admin123)")

    def handle(self, *args, **options) -> None:
        username = options["username"]
        email = options["email"]
        password = options["password"]
        if User.objects.filter(username=username).exists():
            user = User.objects.get(username=username)
            user.set_password(password)
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.role = UserRole.ADMIN
            if user.email != email:
                user.email = email
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f"Пользователь '{username}' обновлен. Пароль установлен.\nЛогин: {username}\nПароль: {password}"
                )
            )
        else:
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Суперпользователь '{username}' создан успешно!\nЛогин: {username}\nПароль: {password}"
                )
            )
