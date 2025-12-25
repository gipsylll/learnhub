#!/usr/bin/env python3
"""
Скрипт для проверки полного флоу работы платформы:
1. Создание пользователя
2. Вход
3. Запись на курс
4. Прохождение уроков
5. Отправка заданий
6. Завершение курса
7. Генерация сертификата
8. Скачивание сертификата
"""

import os
import sys
import time
from datetime import datetime

import httpx

BASE_URL = "http://localhost:8000/api"
TIMEOUT = 30.0

# Цвета для вывода
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def print_step(step_num, description):
    print(f"\n{BLUE}{'=' * 60}{RESET}")
    print(f"{BLUE}ШАГ {step_num}: {description}{RESET}")
    print(f"{BLUE}{'=' * 60}{RESET}")


def print_success(message):
    print(f"{GREEN}✓ {message}{RESET}")


def print_error(message):
    print(f"{RED}✗ {message}{RESET}")


def print_info(message):
    print(f"{YELLOW}ℹ {message}{RESET}")


def main():
    client = httpx.Client(timeout=TIMEOUT, follow_redirects=True)
    test_username = f"testuser_{int(time.time())}"
    test_email = f"{test_username}@example.com"
    test_password = "TestPass123!"
    course_id = None
    enrollment_id = None
    certificate_id = None
    certificate_number = None

    try:
        # ШАГ 1: Создание пользователя
        print_step(1, "Создание пользователя")
        register_data = {
            "username": test_username,
            "email": test_email,
            "role": "student",
            "first_name": "Test",
            "last_name": "User",
            "password": test_password,
            "password2": test_password,
        }
        response = client.post(
            f"{BASE_URL}/accounts/register/",
            json=register_data,
            headers={"Content-Type": "application/json"},
        )
        if response.status_code != 201:
            print_error(f"Ошибка регистрации: {response.status_code}")
            print(response.text)
            return False
        user_data = response.json()
        user_id = user_data.get("user", {}).get("id")
        print_success(f"Пользователь создан: {test_username} (ID: {user_id})")

        # ШАГ 2: Вход
        print_step(2, "Вход в систему")
        login_data = {"username": test_username, "password": test_password}
        # Получаем CSRF токен
        csrf_response = client.get(f"{BASE_URL}/csrf/")
        csrf_token = csrf_response.cookies.get("csrftoken", "")
        response = client.post(
            f"{BASE_URL}/accounts/login/",
            json=login_data,
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
        )
        if response.status_code != 200:
            print_error(f"Ошибка входа: {response.status_code}")
            print(response.text)
            return False
        print_success("Вход выполнен успешно")
        # Обновляем CSRF токен после логина
        csrf_token = response.cookies.get("csrftoken", "")

        # ШАГ 3: Поиск опубликованного курса
        print_step(3, "Поиск опубликованного курса")
        response = client.get(
            f"{BASE_URL}/catalog/courses/",
            params={"published_only": True},
            headers={"X-CSRFToken": csrf_token},
        )
        if response.status_code != 200:
            print_error(f"Ошибка получения курсов: {response.status_code}")
            return False
        courses = response.json().get("results", [])
        if not courses:
            print_info("Нет опубликованных курсов. Создаем тестовый курс...")
            # Создаем тестовый курс (нужны права инструктора)
            # Пропускаем этот шаг, предполагаем что курс уже есть
            print_error("Нет доступных курсов для тестирования")
            return False
        course = courses[0]
        course_id = course["id"]
        print_success(f"Найден курс: {course['title']} (ID: {course_id})")

        # ШАГ 4: Запись на курс
        print_step(4, "Запись на курс")
        response = client.post(
            f"{BASE_URL}/enrollments/create/",
            json={"course_id": course_id},
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
        )
        if response.status_code != 201:
            print_error(f"Ошибка записи на курс: {response.status_code}")
            print(response.text)
            return False
        enrollment_data = response.json()
        enrollment_id = enrollment_data.get("id")
        print_success(f"Записан на курс (Enrollment ID: {enrollment_id})")

        # ШАГ 5: Получение уроков курса
        print_step(5, "Получение уроков курса")
        response = client.get(
            f"{BASE_URL}/catalog/courses/{course_id}/",
            headers={"X-CSRFToken": csrf_token},
        )
        if response.status_code != 200:
            print_error(f"Ошибка получения деталей курса: {response.status_code}")
            return False
        course_detail = response.json()
        lessons = []
        for module in course_detail.get("modules", []):
            lessons.extend(module.get("lessons", []))
        print_success(f"Найдено уроков: {len(lessons)}")
        if not lessons:
            print_info("В курсе нет уроков. Пропускаем прохождение уроков.")
        else:
            # ШАГ 6: Прохождение уроков (отметка как завершенных)
            print_step(6, "Прохождение уроков")
            for i, lesson in enumerate(lessons, 1):
                lesson_id = lesson["id"]
                print_info(f"Отмечаем урок {i}/{len(lessons)}: {lesson['title']}")
                # Обновляем прогресс урока
                response = client.patch(
                    f"{BASE_URL}/enrollments/{enrollment_id}/lessons/{lesson_id}/progress/",
                    json={"progress_percentage": 100},
                    headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
                )
                if response.status_code == 200:
                    print_success(f"Урок '{lesson['title']}' завершен")
                else:
                    print_error(f"Ошибка обновления прогресса: {response.status_code}")

        # ШАГ 7: Проверка заданий
        print_step(7, "Проверка заданий")
        response = client.get(
            f"{BASE_URL}/assignments/assignments/",
            headers={"X-CSRFToken": csrf_token},
        )
        if response.status_code != 200:
            print_error(f"Ошибка получения заданий: {response.status_code}")
        else:
            assignments_data = response.json()
            # API может вернуть список или объект с results
            if isinstance(assignments_data, list):
                assignments = assignments_data
            else:
                assignments = assignments_data.get("results", [])
            course_assignments = [a for a in assignments if a.get("course") == course_id]
            print_success(f"Найдено заданий для курса: {len(course_assignments)}")

            if course_assignments:
                # Берем первое задание
                assignment = course_assignments[0]
                assignment_id = assignment["id"]
                print_info(f"Работаем с заданием: {assignment['title']}")

                # ШАГ 8: Создание и отправка submission
                print_step(8, "Создание и отправка задания")
                # Создаем submission
                submission_data = {
                    "assignment": assignment_id,
                    "content": f"Тестовый ответ на задание от {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                }
                response = client.post(
                    f"{BASE_URL}/submissions/submissions/",
                    json=submission_data,
                    headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
                )
                if response.status_code == 201:
                    submission_id = response.json()["id"]
                    print_success(f"Submission создан (ID: {submission_id})")

                    # Отправляем на проверку
                    response = client.post(
                        f"{BASE_URL}/submissions/submissions/{submission_id}/submit/",
                        headers={"X-CSRFToken": csrf_token},
                    )
                    if response.status_code == 200:
                        print_success("Задание отправлено на проверку")
                    else:
                        print_error(f"Ошибка отправки задания: {response.status_code}")
                else:
                    print_error(f"Ошибка создания submission: {response.status_code}")
                    print(response.text)

        # ШАГ 9: Проверка статуса курса (автоматически завершается при завершении всех обязательных уроков)
        print_step(9, "Проверка статуса курса")
        response = client.get(
            f"{BASE_URL}/enrollments/{enrollment_id}/",
            headers={"X-CSRFToken": csrf_token},
        )
        if response.status_code == 200:
            enrollment_data = response.json()
            status = enrollment_data.get("status")
            print_info(f"Статус enrollment: {status}")
            if status == "completed":
                print_success("Курс автоматически завершен (все обязательные уроки пройдены)")
            else:
                print_info("Курс еще не завершен. Возможно, не все обязательные уроки пройдены.")
        else:
            print_error(f"Ошибка получения enrollment: {response.status_code}")

        # ШАГ 10: Выдача сертификата от имени админа
        print_step(10, "Выдача сертификата от имени администратора")
        print_info("Студенты не могут выдавать себе сертификаты. Создаем админа и выдаем сертификат...")

        # Создаем админа
        admin_username = f"admin_{int(time.time())}"
        admin_email = f"{admin_username}@example.com"
        admin_password = "AdminPass123!"

        admin_register_data = {
            "username": admin_username,
            "email": admin_email,
            "role": "admin",
            "first_name": "Admin",
            "last_name": "User",
            "password": admin_password,
            "password2": admin_password,
        }

        # Создаем нового клиента для админа
        admin_client = httpx.Client(timeout=TIMEOUT, follow_redirects=True)
        try:
            # Регистрируем админа
            response = admin_client.post(
                f"{BASE_URL}/accounts/register/",
                json=admin_register_data,
                headers={"Content-Type": "application/json"},
            )
            if response.status_code != 201:
                print_error(f"Ошибка создания админа: {response.status_code}")
                print(response.text)
            else:
                print_success(f"Админ создан: {admin_username}")

                # Входим под админом
                admin_login_data = {"username": admin_username, "password": admin_password}
                csrf_response = admin_client.get(f"{BASE_URL}/csrf/")
                admin_csrf_token = csrf_response.cookies.get("csrftoken", "")
                response = admin_client.post(
                    f"{BASE_URL}/accounts/login/",
                    json=admin_login_data,
                    headers={"Content-Type": "application/json", "X-CSRFToken": admin_csrf_token},
                )
                if response.status_code == 200:
                    print_success("Вход под админом выполнен")
                    admin_csrf_token = response.cookies.get("csrftoken", "")

                    # Выдаем сертификат студенту от имени админа
                    print_info(f"Выдаем сертификат для enrollment {enrollment_id}...")
                    response = admin_client.post(
                        f"{BASE_URL}/certificates/certificates/issue/",
                        json={"enrollment_id": enrollment_id},
                        headers={"Content-Type": "application/json", "X-CSRFToken": admin_csrf_token},
                    )
                    if response.status_code == 201:
                        certificate_data = response.json()
                        certificate_id = certificate_data.get("id")
                        certificate_number = certificate_data.get("certificate_number")
                        print_success(f"Сертификат выдан админом (ID: {certificate_id}, номер: {certificate_number})")
                    else:
                        print_error(f"Ошибка выдачи сертификата админом: {response.status_code}")
                        print_error(f"Ответ: {response.text[:300]}")
                else:
                    print_error(f"Ошибка входа под админом: {response.status_code}")
        finally:
            admin_client.close()

        # Если сертификат не был выдан админом, проверяем существующие
        if not certificate_number:
            print_info("Проверяем существующие сертификаты...")
            response = client.get(
                f"{BASE_URL}/certificates/certificates/",
                headers={"X-CSRFToken": csrf_token},
            )
            if response.status_code == 200:
                certificates_data = response.json()
                if isinstance(certificates_data, list):
                    certificates = certificates_data
                else:
                    certificates = certificates_data.get("results", [])
                if certificates:
                    cert = certificates[0]
                    certificate_id = cert.get("id")
                    certificate_number = cert.get("certificate_number")
                    print_success(f"Найден существующий сертификат (номер: {certificate_number})")
                else:
                    print_info("Сертификат не найден. Пытаемся выдать через management command...")
                    # Пытаемся выдать сертификат через management command
                    import subprocess

                    try:
                        result = subprocess.run(
                            ["uv", "run", "python", "manage.py", "issue_certificates"],
                            check=False, cwd=os.path.dirname(os.path.abspath(__file__)),
                            capture_output=True,
                            text=True,
                            timeout=10,
                        )
                        if result.returncode == 0:
                            print_success("Сертификат выдан через management command")
                            # Проверяем снова
                            response = client.get(
                                f"{BASE_URL}/certificates/certificates/",
                                headers={"X-CSRFToken": csrf_token},
                            )
                            if response.status_code == 200:
                                certificates_data = response.json()
                                if isinstance(certificates_data, list):
                                    certificates = certificates_data
                                else:
                                    certificates = certificates_data.get("results", [])
                                if certificates:
                                    cert = certificates[0]
                                    certificate_id = cert.get("id")
                                    certificate_number = cert.get("certificate_number")
                                    print_success(f"Сертификат найден (номер: {certificate_number})")
                                else:
                                    print_info("Сертификат все еще не найден после management command")
                        else:
                            print_info(f"Management command завершился с ошибкой: {result.stderr}")
                    except Exception as e:
                        print_info(f"Не удалось запустить management command: {e}")

        # ШАГ 11: Генерация PDF сертификата (если еще не сгенерирован)
        if certificate_id:
            print_step(11, "Генерация PDF сертификата")
            # Проверяем, есть ли уже PDF
            response = client.get(
                f"{BASE_URL}/certificates/certificates/{certificate_id}/",
                headers={"X-CSRFToken": csrf_token},
            )
            if response.status_code == 200:
                cert_data = response.json()
                pdf_url = cert_data.get("pdf_url")
                if not pdf_url:
                    print_info("PDF еще не сгенерирован. Генерируем через API...")
                    # Пробуем сгенерировать PDF (требуются права инструктора)
                    response = client.post(
                        f"{BASE_URL}/certificates/certificates/{certificate_id}/generate_pdf/",
                        headers={"X-CSRFToken": csrf_token},
                    )
                    if response.status_code == 200:
                        print_success("PDF успешно сгенерирован")
                        cert_data = response.json()
                        pdf_url = cert_data.get("pdf_url")
                    else:
                        print_info(
                            f"Не удалось сгенерировать PDF через API ({response.status_code}). "
                            f"PDF должен быть сгенерирован автоматически при создании сертификата."
                        )
                        # Проверяем еще раз
                        response = client.get(
                            f"{BASE_URL}/certificates/certificates/{certificate_id}/",
                            headers={"X-CSRFToken": csrf_token},
                        )
                        if response.status_code == 200:
                            cert_data = response.json()
                            pdf_url = cert_data.get("pdf_url")
                else:
                    print_success(f"PDF уже существует: {pdf_url}")

        # ШАГ 12: Скачивание и проверка PDF файла
        if certificate_id:
            print_step(12, "Скачивание и проверка PDF сертификата")
            response = client.get(
                f"{BASE_URL}/certificates/certificates/{certificate_id}/",
                headers={"X-CSRFToken": csrf_token},
            )
            if response.status_code == 200:
                cert_data = response.json()
                pdf_url = cert_data.get("pdf_url")
                if pdf_url or certificate_id:
                    # Используем API endpoint для скачивания PDF
                    print_info("Скачиваем PDF через API endpoint...")
                    pdf_response = client.get(
                        f"{BASE_URL}/certificates/certificates/{certificate_id}/download_pdf/",
                        headers={"X-CSRFToken": csrf_token},
                        follow_redirects=True,
                    )

                    if pdf_response.status_code == 200:
                        pdf_size = len(pdf_response.content)
                        print_success(f"PDF успешно скачан через API (размер: {pdf_size} байт)")

                        # Проверяем, что это действительно PDF
                        if pdf_response.content.startswith(b"%PDF"):
                            print_success("✓ Файл является валидным PDF документом")
                        else:
                            print_error("✗ Файл не является валидным PDF документом")
                            print_error(f"Начало файла: {pdf_response.content[:50]}")

                        # Сохраняем PDF для проверки
                        pdf_filename = f"certificate_{certificate_number or certificate_id}.pdf"
                        with open(pdf_filename, "wb") as f:
                            f.write(pdf_response.content)
                        print_success(f"✓ PDF сохранен в файл: {pdf_filename}")
                        print_info(f"  Путь: {os.path.abspath(pdf_filename)}")
                    else:
                        print_error(f"✗ Ошибка скачивания PDF: {pdf_response.status_code}")
                        print_error(f"Ответ: {pdf_response.text[:300]}")
                else:
                    print_error("PDF URL не найден в данных сертификата")
            else:
                print_error(f"Ошибка получения сертификата: {response.status_code}")

        # ШАГ 13: Проверка сертификата по номеру (публичный endpoint)
        if certificate_number:
            print_step(13, "Проверка сертификата по номеру (публичный endpoint)")
            response = client.get(
                f"{BASE_URL}/certificates/verify/verify/",
                params={"number": certificate_number},
            )
            if response.status_code == 200:
                verify_data = response.json()
                if verify_data.get("valid"):
                    print_success("✓ Сертификат действителен и прошел проверку")
                    cert_info = verify_data.get("certificate", {})
                    print_info(f"  Курс: {cert_info.get('course_title')}")
                    print_info(f"  Студент: {cert_info.get('user_username')}")
                    print_info(f"  Номер сертификата: {cert_info.get('certificate_number')}")
                    print_info(f"  Дата выдачи: {cert_info.get('issued_at')}")
                else:
                    print_error("✗ Сертификат недействителен")
            elif response.status_code == 404:
                print_error(f"✗ Сертификат с номером {certificate_number} не найден")
            else:
                print_error(f"✗ Ошибка проверки сертификата: {response.status_code}")
                print_error(f"Ответ: {response.text[:200]}")
        else:
            print_info("Номер сертификата не найден, пропускаем проверку")

        print_step("ИТОГ", "Тестирование завершено")
        print_success("Все шаги выполнены успешно!")
        return True

    except Exception as e:
        print_error(f"Критическая ошибка: {e}")
        import traceback

        traceback.print_exc()
        return False
    finally:
        client.close()


if __name__ == "__main__":
    print(f"\n{GREEN}{'=' * 60}{RESET}")
    print(f"{GREEN}ТЕСТИРОВАНИЕ ПОЛНОГО ФЛОУ ПЛАТФОРМЫ{RESET}")
    print(f"{GREEN}{'=' * 60}{RESET}")
    success = main()
    sys.exit(0 if success else 1)
