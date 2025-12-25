from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CoursePrerequisite, Lesson, Module
from apps.enrollments.models import CourseEnrollment


class Command(BaseCommand):
    help = "Создает тестовые данные: курсы, модули, уроки, пользователей и записи"

    def add_arguments(self, parser) -> None:
        parser.add_argument("--clear", action="store_true", help="Удалить существующие данные перед созданием новых")

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        if options["clear"]:
            self.stdout.write(self.style.WARNING("Удаление существующих данных..."))
            CourseEnrollment.objects.all().delete()
            CoursePrerequisite.objects.all().delete()
            Lesson.objects.all().delete()
            Module.objects.all().delete()
            Course.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS("Данные удалены"))
        self.stdout.write("Создание пользователей...")
        instructor, _ = User.objects.get_or_create(
            username="instructor",
            defaults={
                "email": "instructor@example.com",
                "role": UserRole.INSTRUCTOR,
                "first_name": "Иван",
                "last_name": "Преподаватель",
            },
        )
        if not instructor.check_password("instructor123"):
            instructor.set_password("instructor123")
            instructor.save()
        student1, _ = User.objects.get_or_create(
            username="student1",
            defaults={
                "email": "student1@example.com",
                "role": UserRole.STUDENT,
                "first_name": "Алексей",
                "last_name": "Студент",
            },
        )
        if not student1.check_password("student123"):
            student1.set_password("student123")
            student1.save()
        student2, _ = User.objects.get_or_create(
            username="student2",
            defaults={
                "email": "student2@example.com",
                "role": UserRole.STUDENT,
                "first_name": "Мария",
                "last_name": "Ученица",
            },
        )
        if not student2.check_password("student123"):
            student2.set_password("student123")
            student2.save()
        self.stdout.write(
            self.style.SUCCESS(
                "Пользователи созданы:\n  - instructor / instructor123\n  - student1 / student123\n  - student2 / student123"
            )
        )
        self.stdout.write("Создание курсов...")
        python_course, _ = Course.objects.get_or_create(
            title="Python для начинающих",
            defaults={
                "description": "Изучите основы программирования на Python. Курс подходит для тех, кто только начинает свой путь в программировании.",
                "instructor": instructor,
                "level": "beginner",
                "is_published": True,
            },
        )
        django_course, _ = Course.objects.get_or_create(
            title="Django Web Development",
            defaults={
                "description": "Научитесь создавать веб-приложения с помощью Django. Изучите модели, представления, шаблоны и API.",
                "instructor": instructor,
                "level": "intermediate",
                "is_published": True,
            },
        )
        react_course, _ = Course.objects.get_or_create(
            title="Advanced React Development",
            defaults={
                "description": "Продвинутые техники разработки на React. Hooks, Context API, оптимизация производительности.",
                "instructor": instructor,
                "level": "advanced",
                "is_published": True,
            },
        )
        data_science_course, _ = Course.objects.get_or_create(
            title="Data Science Fundamentals",
            defaults={
                "description": "Основы науки о данных. Работа с данными, визуализация, машинное обучение и статистика.",
                "instructor": instructor,
                "level": "intermediate",
                "is_published": True,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Создано курсов: {Course.objects.count()}"))
        self.stdout.write("Создание модулей и уроков для Python курса...")
        python_module1, _ = Module.objects.get_or_create(
            course=python_course,
            order_number=1,
            defaults={"title": "Введение в Python", "description": "Основы синтаксиса и первые программы"},
        )
        Lesson.objects.get_or_create(
            module=python_module1,
            order_number=1,
            defaults={
                "title": "Установка Python и настройка окружения",
                "description": "Как установить Python и настроить рабочее окружение",
                "content": "Python можно установить с официального сайта python.org...",
                "duration_minutes": 15,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=python_module1,
            order_number=2,
            defaults={
                "title": "Переменные и типы данных",
                "description": "Изучаем переменные, строки, числа и булевы значения",
                "content": "В Python переменные создаются простым присваиванием...",
                "duration_minutes": 25,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=python_module1,
            order_number=3,
            defaults={
                "title": "Операторы и выражения",
                "description": "Арифметические и логические операторы",
                "content": "Python поддерживает стандартные арифметические операции...",
                "duration_minutes": 20,
                "is_mandatory": True,
            },
        )
        python_module2, _ = Module.objects.get_or_create(
            course=python_course,
            order_number=2,
            defaults={"title": "Управляющие конструкции", "description": "Условия, циклы и функции"},
        )
        Lesson.objects.get_or_create(
            module=python_module2,
            order_number=1,
            defaults={
                "title": "Условные операторы if/else",
                "description": "Принятие решений в программах",
                "content": "Условные операторы позволяют выполнять код в зависимости от условий...",
                "duration_minutes": 30,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=python_module2,
            order_number=2,
            defaults={
                "title": "Циклы for и while",
                "description": "Повторение действий в программах",
                "content": "Циклы позволяют выполнять код многократно...",
                "duration_minutes": 35,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=python_module2,
            order_number=3,
            defaults={
                "title": "Функции",
                "description": "Создание и использование функций",
                "content": "Функции позволяют организовать код в переиспользуемые блоки...",
                "duration_minutes": 40,
                "is_mandatory": True,
            },
        )
        self.stdout.write("Создание модулей и уроков для Django курса...")
        django_module1, _ = Module.objects.get_or_create(
            course=django_course,
            order_number=1,
            defaults={"title": "Основы Django", "description": "Установка и создание первого проекта"},
        )
        Lesson.objects.get_or_create(
            module=django_module1,
            order_number=1,
            defaults={
                "title": "Установка Django и создание проекта",
                "description": "Настройка Django окружения",
                "content": "Django устанавливается через pip: pip install django...",
                "duration_minutes": 20,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=django_module1,
            order_number=2,
            defaults={
                "title": "Модели Django",
                "description": "Создание моделей данных",
                "content": "Модели в Django определяют структуру данных...",
                "duration_minutes": 45,
                "is_mandatory": True,
            },
        )
        django_module2, _ = Module.objects.get_or_create(
            course=django_course,
            order_number=2,
            defaults={"title": "Представления и URL", "description": "Создание представлений и маршрутизация"},
        )
        Lesson.objects.get_or_create(
            module=django_module2,
            order_number=1,
            defaults={
                "title": "Функциональные представления",
                "description": "Создание простых представлений",
                "content": "Представления обрабатывают HTTP запросы...",
                "duration_minutes": 30,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=django_module2,
            order_number=2,
            defaults={
                "title": "Класс-базированные представления",
                "description": "Использование CBV",
                "content": "Класс-базированные представления предоставляют больше гибкости...",
                "duration_minutes": 40,
                "is_mandatory": True,
            },
        )
        self.stdout.write("Создание модулей и уроков для React курса...")
        react_module1, _ = Module.objects.get_or_create(
            course=react_course,
            order_number=1,
            defaults={"title": "React Hooks", "description": "Современный подход к состоянию"},
        )
        Lesson.objects.get_or_create(
            module=react_module1,
            order_number=1,
            defaults={
                "title": "useState и useEffect",
                "description": "Основные хуки React",
                "content": "Хуки позволяют использовать состояние в функциональных компонентах...",
                "duration_minutes": 50,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=react_module1,
            order_number=2,
            defaults={
                "title": "Кастомные хуки",
                "description": "Создание переиспользуемой логики",
                "content": "Кастомные хуки позволяют извлекать логику компонентов...",
                "duration_minutes": 45,
                "is_mandatory": True,
            },
        )
        self.stdout.write("Создание модулей и уроков для Data Science курса...")
        ds_module1, _ = Module.objects.get_or_create(
            course=data_science_course,
            order_number=1,
            defaults={"title": "Работа с данными", "description": "Pandas и NumPy"},
        )
        Lesson.objects.get_or_create(
            module=ds_module1,
            order_number=1,
            defaults={
                "title": "Введение в Pandas",
                "description": "Работа с DataFrame",
                "content": "Pandas - мощная библиотека для работы с данными...",
                "duration_minutes": 60,
                "is_mandatory": True,
            },
        )
        Lesson.objects.get_or_create(
            module=ds_module1,
            order_number=2,
            defaults={
                "title": "NumPy основы",
                "description": "Массивы и операции",
                "content": "NumPy предоставляет эффективные массивы и операции...",
                "duration_minutes": 50,
                "is_mandatory": True,
            },
        )
        self.stdout.write("Создание prerequisites...")
        CoursePrerequisite.objects.get_or_create(course=django_course, prerequisite_course=python_course)
        self.stdout.write(
            self.style.SUCCESS(
                f"Создано:\n  - Модулей: {Module.objects.count()}\n  - Уроков: {Lesson.objects.count()}\n  - Prerequisites: {CoursePrerequisite.objects.count()}"
            )
        )
        self.stdout.write("Создание записей на курсы...")
        from apps.enrollments.services.enrollment import EnrollmentService

        enrollment_service = EnrollmentService()
        try:
            enrollment_service.enroll_user(student1, python_course)
            self.stdout.write(self.style.SUCCESS(f"  - {student1.username} записан на {python_course.title}"))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  - Не удалось записать {student1.username}: {e}"))
        try:
            enrollment_service.enroll_user(student1, django_course)
            self.stdout.write(self.style.SUCCESS(f"  - {student1.username} записан на {django_course.title}"))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  - Не удалось записать {student1.username}: {e}"))
        try:
            enrollment_service.enroll_user(student2, react_course)
            self.stdout.write(self.style.SUCCESS(f"  - {student2.username} записан на {react_course.title}"))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  - Не удалось записать {student2.username}: {e}"))
        self.stdout.write(
            self.style.SUCCESS(
                f"\n✅ Тестовые данные созданы успешно!\n\nПользователи:\n  - admin / admin123 (суперпользователь)\n  - instructor / instructor123 (преподаватель)\n  - student1 / student123 (студент)\n  - student2 / student123 (студент)\n\nКурсы:\n  - {python_course.title} (beginner)\n  - {django_course.title} (intermediate, требует Python)\n  - {react_course.title} (advanced)\n  - {data_science_course.title} (intermediate)\n\nВсего создано:\n  - Курсов: {Course.objects.count()}\n  - Модулей: {Module.objects.count()}\n  - Уроков: {Lesson.objects.count()}\n  - Записей: {CourseEnrollment.objects.count()}"
            )
        )
