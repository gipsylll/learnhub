import random
import uuid
from typing import Any

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import UserRole
from apps.catalog.models import Course, CourseLevel, Lesson, Module

UserModel = get_user_model()


class Command(BaseCommand):
    help = "Генерирует тестовые данные: курсы, модули и уроки"

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument("--lessons", type=int, default=100000, help="Количество уроков для генерации")
        parser.add_argument("--courses", type=int, default=100, help="Количество курсов для генерации")
        parser.add_argument("--modules-per-course", type=int, default=10, help="Количество модулей на курс")
        parser.add_argument(
            "--lessons-per-module",
            type=int,
            default=None,
            help="Количество уроков на модуль (автоматически вычисляется если не указано)",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        num_lessons = options["lessons"]
        num_courses = options["courses"]
        modules_per_course = options["modules_per_course"]
        lessons_per_module = options["lessons_per_module"]
        if lessons_per_module is None:
            lessons_per_module = num_lessons // (num_courses * modules_per_course)
            lessons_per_module = max(lessons_per_module, 1)
        self.stdout.write("=" * 60)
        self.stdout.write("Генерация тестовых данных")
        self.stdout.write("=" * 60)
        self.stdout.write(f"Курсов: {num_courses}")
        self.stdout.write(f"Модулей на курс: {modules_per_course}")
        self.stdout.write(f"Уроков на модуль: {lessons_per_module}")
        self.stdout.write(f"Всего модулей: {num_courses * modules_per_course}")
        self.stdout.write(f"Всего уроков: {num_courses * modules_per_course * lessons_per_module}")
        self.stdout.write("=" * 60)
        with transaction.atomic():
            instructor, created = UserModel.objects.get_or_create(
                username="test_instructor",
                email="instructor@example.com",
                defaults={"password": "testpassword123", "role": UserRole.INSTRUCTOR},
            )
            if created:
                self.stdout.write(self.style.SUCCESS("✓ Создан тестовый инструктор."))
            else:
                self.stdout.write("✓ Тестовый инструктор уже существует.")
            self.stdout.write("\nУдаление старых данных...")
            Lesson.objects.all().delete()
            Module.objects.all().delete()
            Course.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("✓ Старые данные удалены."))
            self.stdout.write(f"\nСоздание {num_courses} курсов...")
            courses_to_create: list[Course] = []
            for i in range(num_courses):
                course = Course(
                    id=uuid.uuid4(),
                    title=f"Курс {i + 1}: Основы Python и Django",
                    description=f"Подробный курс по основам Python и Django {i + 1}",
                    instructor=instructor,
                    level=random.choice(list(CourseLevel)),
                    tags=random.sample(
                        ["Python", "Django", "Web", "Backend", "Database", "API"], k=random.randint(1, 3)
                    ),
                    is_published=random.choice([True, False]),
                )
                courses_to_create.append(course)
                if (i + 1) % 10 == 0:
                    self.stdout.write(f"  Обработано курсов: {i + 1}/{num_courses}")
            Course.objects.bulk_create(courses_to_create, batch_size=1000)
            self.stdout.write(self.style.SUCCESS(f"✓ Создано {num_courses} курсов."))
            total_modules = num_courses * modules_per_course
            self.stdout.write(f"\nСоздание {total_modules} модулей...")
            modules_to_create: list[Module] = []
            for course in Course.objects.all():
                for i in range(modules_per_course):
                    module = Module(
                        id=uuid.uuid4(),
                        course=course,
                        title=f"Модуль {i + 1} курса {course.title}",
                        description=f"Описание модуля {i + 1}",
                        order_number=i + 1,
                        is_mandatory=random.choice([True, False]),
                    )
                    modules_to_create.append(module)
                    if len(modules_to_create) % 100 == 0:
                        self.stdout.write(f"  Обработано модулей: {len(modules_to_create)}/{total_modules}")
            Module.objects.bulk_create(modules_to_create, batch_size=1000)
            self.stdout.write(self.style.SUCCESS(f"✓ Создано {len(modules_to_create)} модулей."))
            total_lessons = total_modules * lessons_per_module
            self.stdout.write(f"\nСоздание {total_lessons} уроков...")
            lessons_to_create: list[Lesson] = []
            for module in Module.objects.all():
                for i in range(lessons_per_module):
                    lesson = Lesson(
                        id=uuid.uuid4(),
                        module=module,
                        title=f"Урок {i + 1} модуля {module.title}",
                        content=f"Содержание урока {i + 1}",
                        video_url=f"http://example.com/video/{uuid.uuid4()}",
                        duration_minutes=random.randint(5, 60),
                        order_number=i + 1,
                        is_mandatory=random.choice([True, False]),
                    )
                    lessons_to_create.append(lesson)
                    if len(lessons_to_create) % 1000 == 0:
                        self.stdout.write(f"  Обработано уроков: {len(lessons_to_create)}/{total_lessons}")
            Lesson.objects.bulk_create(lessons_to_create, batch_size=1000)
            self.stdout.write(self.style.SUCCESS(f"✓ Создано {len(lessons_to_create)} уроков."))
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("Генерация завершена!"))
        self.stdout.write("=" * 60)
        self.stdout.write(f"Курсов: {Course.objects.count()}")
        self.stdout.write(f"Модулей: {Module.objects.count()}")
        self.stdout.write(f"Уроков: {Lesson.objects.count()}")
        self.stdout.write("=" * 60)
