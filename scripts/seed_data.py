import os
import sys

import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "apps.settings")
django.setup()
from django.db import transaction

from apps.accounts.models import User, UserRole
from apps.catalog.models import Course, CoursePrerequisite, Lesson, Module
from apps.enrollments.models import CourseEnrollment
from apps.enrollments.services.enrollment import EnrollmentService


@transaction.atomic
def main():
    print("Создание тестовых данных...")
    print("Создание пользователей...")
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
    print("✅ Пользователи созданы")
    print("Создание курсов...")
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
    print(f"✅ Создано курсов: {Course.objects.count()}")
    print("Создание модулей и уроков...")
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
            "content": "Функции позволяют организовать код в переиспользуемые блоки...",
            "duration_minutes": 40,
            "is_mandatory": True,
        },
    )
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
            "content": "Модели в Django определяют структуру данных...",
            "duration_minutes": 45,
            "is_mandatory": True,
        },
    )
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
            "content": "Хуки позволяют использовать состояние в функциональных компонентах...",
            "duration_minutes": 50,
            "is_mandatory": True,
        },
    )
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
            "content": "Pandas - мощная библиотека для работы с данными...",
            "duration_minutes": 60,
            "is_mandatory": True,
        },
    )
    CoursePrerequisite.objects.get_or_create(course=django_course, required_course=python_course)
    print(f"✅ Создано модулей: {Module.objects.count()}, уроков: {Lesson.objects.count()}")
    print("Создание записей на курсы...")
    enrollment_service = EnrollmentService()
    try:
        enrollment_service.enroll_user(student1, python_course)
        print(f"  ✅ {student1.username} записан на {python_course.title}")
    except Exception as e:
        print(f"  ⚠️  Не удалось записать {student1.username}: {e}")
    try:
        enrollment_service.enroll_user(student2, react_course)
        print(f"  ✅ {student2.username} записан на {react_course.title}")
    except Exception as e:
        print(f"  ⚠️  Не удалось записать {student2.username}: {e}")
    print("\n✅ Тестовые данные созданы успешно!")
    print("\nПользователи:")
    print("  - admin / admin123 (суперпользователь)")
    print("  - instructor / instructor123 (преподаватель)")
    print("  - student1 / student123 (студент)")
    print("  - student2 / student123 (студент)")
    print("\nВсего создано:")
    print(f"  - Курсов: {Course.objects.count()}")
    print(f"  - Модулей: {Module.objects.count()}")
    print(f"  - Уроков: {Lesson.objects.count()}")
    print(f"  - Записей: {CourseEnrollment.objects.count()}")


if __name__ == "__main__":
    main()
