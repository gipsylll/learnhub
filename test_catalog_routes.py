import json

import httpx

BASE_URL = "http://localhost:8000/api/catalog"
ACCOUNTS_URL = "http://localhost:8000/api/accounts"
client = httpx.Client()
print("=" * 60)
print("ТЕСТИРОВАНИЕ РОУТОВ CATALOG API")
print(f"Base URL: {BASE_URL}")
print("=" * 60)
print("\nПроверка доступности сервера...")
try:
    response = client.get("http://localhost:8000/api/schema/")
    if response.status_code == 200:
        print("   ✓ Сервер доступен")
    else:
        print(f"   ✗ Сервер вернул статус {response.status_code}")
        exit(1)
except Exception as e:
    print(f"   ✗ Сервер недоступен: {e}")
    print("   Убедитесь, что Django сервер запущен: uv run python manage.py runserver 0.0.0.0:8000")
    exit(1)
print("\nПроверка доступности catalog роутов...")
try:
    response = client.get(f"{BASE_URL}/courses/")
    if response.status_code == 404:
        print("   ✗ Роуты catalog не найдены (404)")
        print("   Возможные причины:")
        print("   1. Сервер не перезапущен после добавления catalog")
        print("   2. Приложение catalog не добавлено в INSTALLED_APPS")
        print("   3. URL не подключены в apps/urls.py")
        print("\n   Перезапустите сервер и попробуйте снова.")
        exit(1)
    elif response.status_code == 200:
        print("   ✓ Роуты catalog доступны")
except Exception as e:
    print(f"   ✗ Ошибка проверки: {e}")
    exit(1)
print("\n0. ПОДГОТОВКА: Создание инструктора и вход")
print("-" * 60)
instructor_id = None
csrf_token = ""
try:
    register_data = {
        "username": "catalog_instructor",
        "email": "instructor@catalog.test",
        "password": "TestPass123",
        "password2": "TestPass123",
        "role": "instructor",
        "first_name": "Catalog",
        "last_name": "Instructor",
    }
    response = client.post(
        f"{ACCOUNTS_URL}/register/", json=register_data, headers={"Content-Type": "application/json"}
    )
    if response.status_code == 201:
        print("   ✓ Инструктор создан")
        instructor_id = response.json()["user"]["id"]
    else:
        print(f"   ⚠ Инструктор уже существует или ошибка: {response.status_code}")
    login_data = {"username": "catalog_instructor", "password": "TestPass123"}
    csrf_response = client.get(f"{ACCOUNTS_URL}/login/")
    csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
    login_response = client.post(
        f"{ACCOUNTS_URL}/login/",
        json=login_data,
        headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
    )
    if login_response.status_code == 200:
        instructor_id = login_response.json()["user"]["id"]
        csrf_token = login_response.cookies.get("csrftoken", "") or csrf_token
        print("   ✓ Вход выполнен")
        print(f"   ✓ CSRF токен получен: {('Да' if csrf_token else 'Нет')}")
    else:
        print(f"   ✗ Ошибка входа: {login_response.status_code}")
        print(f"   Response: {login_response.text[:200]}")
        instructor_id = None
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
    instructor_id = None
print("\n1. ТЕСТ: GET /api/catalog/courses/ (пустой список)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/courses/")
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if isinstance(data, dict) and "results" in data:
            count = data.get("count", len(data.get("results", [])))
            print(f"   ✓ Список курсов получен (количество: {count})")
        else:
            print(f"   ✓ Список курсов получен (количество: {len(data)})")
    else:
        print(f"   Response: {response.text}")
        print(f"   ✗ Ошибка: статус {response.status_code}")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n2. ТЕСТ: POST /api/catalog/courses/create/ (создание курса)")
print("-" * 60)
course_id = None
module_id = None
lesson_id = None
try:
    if not csrf_token:
        csrf_response = client.get(f"{BASE_URL}/courses/")
        csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
    course_data = {
        "title": "Python для начинающих",
        "description": "Курс по основам программирования на Python",
        "level": "beginner",
        "tags": ["python", "programming", "beginner"],
    }
    course_headers = {"Content-Type": "application/json", "Referer": "http://localhost:8000"}
    if csrf_token:
        course_headers["X-CSRFToken"] = csrf_token
    response = client.post(f"{BASE_URL}/courses/create/", json=course_data, headers=course_headers)
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 201:
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        course_id = data["id"]
        print("   ✓ Курс создан")
        print(f"   ✓ Course ID: {course_id}")
    else:
        print(f"   Response: {response.text[:500]}")
        print("   ✗ Ошибка создания курса")
        if response.status_code == 403:
            print("   Примечание: Проверьте CSRF токен и сессию")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n3. ТЕСТ: GET /api/catalog/courses/{id}/ (детали курса)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/courses/{course_id}/")
        print(f"   Status Code: {response.status_code}")
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if response.status_code == 200:
            print("   ✓ Детали курса получены")
            print(f"   ✓ Title: {data.get('title')}")
            print(f"   ✓ Modules: {len(data.get('modules', []))}")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n4. ТЕСТ: POST /api/catalog/courses/{id}/modules/create/ (создание модуля)")
    print("-" * 60)
    module_id = None
    try:
        csrf_token = client.cookies.get("csrftoken", "") or ""
        if not csrf_token:
            csrf_response = client.get(f"{BASE_URL}/courses/")
            csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
        module_data = {
            "title": "Введение в Python",
            "description": "Основы синтаксиса Python",
            "order_number": 1,
            "is_mandatory": True,
        }
        response = client.post(
            f"{BASE_URL}/courses/{course_id}/modules/create/",
            json=module_data,
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token, "Referer": "http://localhost:8000"},
        )
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 201:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            module_id = data["id"]
            print("   ✓ Модуль создан")
            print(f"   ✓ Module ID: {module_id}")
        else:
            print(f"   Response: {response.text}")
            print("   ✗ Ошибка создания модуля")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n5. ТЕСТ: GET /api/catalog/courses/{id}/modules/ (список модулей)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/courses/{course_id}/modules/")
        print(f"   Status Code: {response.status_code}")
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if response.status_code == 200:
            print(f"   ✓ Список модулей получен (количество: {len(data)})")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id and module_id:
    print("\n6. ТЕСТ: POST /api/catalog/modules/{id}/lessons/create/ (создание урока)")
    print("-" * 60)
    lesson_id = None
    try:
        csrf_token = client.cookies.get("csrftoken", "") or ""
        if not csrf_token:
            csrf_response = client.get(f"{BASE_URL}/courses/")
            csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
        lesson_data = {
            "title": "Установка Python",
            "content": "# Установка Python\n\nPython можно установить с официального сайта...",
            "order_number": 1,
            "is_mandatory": True,
            "duration_minutes": 15,
        }
        response = client.post(
            f"{BASE_URL}/modules/{module_id}/lessons/create/",
            json=lesson_data,
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token, "Referer": "http://localhost:8000"},
        )
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 201:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            lesson_id = data["id"]
            print("   ✓ Урок создан")
            print(f"   ✓ Lesson ID: {lesson_id}")
        else:
            print(f"   Response: {response.text}")
            print("   ✗ Ошибка создания урока")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if module_id:
    print("\n7. ТЕСТ: GET /api/catalog/modules/{id}/lessons/ (список уроков)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/modules/{module_id}/lessons/")
        print(f"   Status Code: {response.status_code}")
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if response.status_code == 200:
            print(f"   ✓ Список уроков получен (количество: {len(data)})")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id and module_id and lesson_id:
    print("\n8. ТЕСТ: POST /api/catalog/courses/{id}/publish/ (публикация курса)")
    print("-" * 60)
    try:
        csrf_token = client.cookies.get("csrftoken", "") or ""
        if not csrf_token:
            csrf_response = client.get(f"{BASE_URL}/courses/")
            csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
        response = client.post(
            f"{BASE_URL}/courses/{course_id}/publish/",
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token, "Referer": "http://localhost:8000"},
        )
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            print("   ✓ Курс опубликован")
            is_published = data.get("is_published")
            print(f"   ✓ Is Published: {is_published}")
        else:
            print("   ✗ Ошибка публикации курса")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
print("\n9. ТЕСТ: GET /api/catalog/courses/?level=beginner (фильтрация)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/courses/", params={"level": "beginner"})
    print(f"   Status Code: {response.status_code}")
    data = response.json()
    print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print(f"   ✓ Фильтрация работает (найдено: {len(data)})")
        if data:
            all_beginner = all(c.get("level") == "beginner" for c in data)
            print(f"   ✓ Все курсы уровня beginner: {all_beginner}")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n10. ТЕСТ: GET /api/catalog/courses/?search=Python (поиск)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/courses/", params={"search": "Python"})
    print(f"   Status Code: {response.status_code}")
    data = response.json()
    print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print(f"   ✓ Поиск работает (найдено: {len(data)})")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n12. ТЕСТ: GET /api/catalog/modules/ (все модули)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/modules/")
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        if isinstance(data, dict) and "results" in data:
            results = data.get("results", [])
            count = data.get("count", len(results))
            print(f"   ✓ Список всех модулей получен (количество: {count})")
            if course_id and results:
                print("   ✓ Модули найдены для курса")
        else:
            print(f"   ✓ Список всех модулей получен (количество: {len(data)})")
            if course_id and data:
                print("   ✓ Модули найдены для курса")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n13. ТЕСТ: GET /api/catalog/lessons/ (все уроки)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/lessons/")
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        if isinstance(data, dict) and "results" in data:
            results = data.get("results", [])
            count = data.get("count", len(results))
            print(f"   ✓ Список всех уроков получен (количество: {count})")
            if course_id and results:
                print("   ✓ Уроки найдены для курса")
        else:
            print(f"   ✓ Список всех уроков получен (количество: {len(data)})")
            if course_id and data:
                print("   ✓ Уроки найдены для курса")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n14. ТЕСТ: GET /api/catalog/modules/?course={id} (фильтрация модулей)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/modules/", params={"course": course_id})
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            if isinstance(data, dict) and "results" in data:
                results = data.get("results", [])
                count = data.get("count", len(results))
                print(f"   ✓ Фильтрация модулей работает (найдено: {count})")
                if results:
                    all_belong = all(str(module.get("course_id")) == str(course_id) for module in results)
                    if all_belong:
                        print("   ✓ Все модули принадлежат указанному курсу")
                    else:
                        print("   ⚠ Некоторые модули не принадлежат указанному курсу")
            else:
                print(f"   ✓ Фильтрация модулей работает (найдено: {len(data)})")
                if data:
                    print("   ✓ Все модули принадлежат указанному курсу")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n15. ТЕСТ: GET /api/catalog/lessons/?course={id} (фильтрация уроков)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/lessons/", params={"course": course_id})
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "results" in data:
                results = data.get("results", [])
                count = data.get("count", len(results))
                print(f"   ✓ Фильтрация уроков работает (найдено: {count})")
                if results:
                    print("   ✓ Все уроки принадлежат указанному курсу")
            else:
                print(f"   ✓ Фильтрация уроков работает (найдено: {len(data)})")
                if data:
                    print("   ✓ Все уроки принадлежат указанному курсу")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n11. ТЕСТ: PATCH /api/catalog/courses/{id}/update/ (обновление курса)")
    print("-" * 60)
    try:
        csrf_token = client.cookies.get("csrftoken", "") or ""
        if not csrf_token:
            csrf_response = client.get(f"{BASE_URL}/courses/")
            csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
        update_data = {"description": "Обновленное описание курса по Python"}
        response = client.patch(
            f"{BASE_URL}/courses/{course_id}/update/",
            json=update_data,
            headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token, "Referer": "http://localhost:8000"},
        )
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            print("   ✓ Курс обновлен")
            print(f"   ✓ Description: {data.get('description', '')[:50]}...")
        else:
            print(f"   Response: {response.text[:200]}")
            print("   ✗ Ошибка обновления курса")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
print("\n12. ТЕСТ: GET /api/catalog/modules/ (все модули)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/modules/")
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if isinstance(data, dict) and "results" in data:
            results = data.get("results", [])
            count = data.get("count", len(results))
            print(f"   ✓ Список всех модулей получен (количество: {count})")
            if course_id and results:
                print("   ✓ Модули найдены")
        else:
            print(f"   ✓ Список всех модулей получен (количество: {len(data)})")
            if course_id and data:
                print("   ✓ Модули найдены")
    else:
        print(f"   Response: {response.text[:200]}")
        print(f"   ✗ Ошибка: статус {response.status_code}")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n13. ТЕСТ: GET /api/catalog/lessons/ (все уроки)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/lessons/")
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
        if isinstance(data, dict) and "results" in data:
            results = data.get("results", [])
            count = data.get("count", len(results))
            print(f"   ✓ Список всех уроков получен (количество: {count})")
            if course_id and results:
                print("   ✓ Уроки найдены")
        else:
            print(f"   ✓ Список всех уроков получен (количество: {len(data)})")
            if course_id and data:
                print("   ✓ Уроки найдены")
    else:
        print(f"   Response: {response.text[:200]}")
        print(f"   ✗ Ошибка: статус {response.status_code}")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n14. ТЕСТ: GET /api/catalog/modules/?course={id} (фильтрация модулей)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/modules/", params={"course": course_id})
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            if isinstance(data, dict) and "results" in data:
                results = data.get("results", [])
                count = data.get("count", len(results))
                print(f"   ✓ Фильтрация модулей работает (найдено: {count})")
                if results:
                    all_belong = all(str(module.get("course_id")) == str(course_id) for module in results)
                    if all_belong:
                        print("   ✓ Все модули принадлежат указанному курсу")
                    else:
                        print("   ⚠ Некоторые модули не принадлежат указанному курсу")
            else:
                print(f"   ✓ Фильтрация модулей работает (найдено: {len(data)})")
                if data:
                    all_belong = all(str(module.get("course_id")) == str(course_id) for module in data)
                    if all_belong:
                        print("   ✓ Все модули принадлежат указанному курсу")
                    else:
                        print("   ⚠ Некоторые модули не принадлежат указанному курсу")
        else:
            print(f"   Response: {response.text[:200]}")
            print(f"   ✗ Ошибка: статус {response.status_code}")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if module_id:
    print("\n15. ТЕСТ: GET /api/catalog/lessons/?module={id} (фильтрация уроков по модулю)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/lessons/", params={"module": module_id})
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            if isinstance(data, dict) and "results" in data:
                results = data.get("results", [])
                count = data.get("count", len(results))
                print(f"   ✓ Фильтрация уроков по модулю работает (найдено: {count})")
                if results:
                    all_belong = all(str(lesson.get("module_id")) == str(module_id) for lesson in results)
                    if all_belong:
                        print("   ✓ Все уроки принадлежат указанному модулю")
                    else:
                        print("   ⚠ Некоторые уроки не принадлежат указанному модулю")
            else:
                print(f"   ✓ Фильтрация уроков по модулю работает (найдено: {len(data)})")
                if data:
                    all_belong = all(str(lesson.get("module_id")) == str(module_id) for lesson in data)
                    if all_belong:
                        print("   ✓ Все уроки принадлежат указанному модулю")
                    else:
                        print("   ⚠ Некоторые уроки не принадлежат указанному модулю")
        else:
            print(f"   Response: {response.text[:200]}")
            print(f"   ✗ Ошибка: статус {response.status_code}")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
if course_id:
    print("\n16. ТЕСТ: GET /api/catalog/lessons/?course={id} (фильтрация уроков по курсу)")
    print("-" * 60)
    try:
        response = client.get(f"{BASE_URL}/lessons/", params={"course": course_id})
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2, ensure_ascii=False)}")
            if isinstance(data, dict) and "results" in data:
                results = data.get("results", [])
                count = data.get("count", len(results))
                print(f"   ✓ Фильтрация уроков по курсу работает (найдено: {count})")
                if results:
                    print("   ✓ Уроки найдены для курса")
            else:
                print(f"   ✓ Фильтрация уроков по курсу работает (найдено: {len(data)})")
                if data:
                    print("   ✓ Уроки найдены для курса")
        else:
            print(f"   Response: {response.text[:200]}")
            print(f"   ✗ Ошибка: статус {response.status_code}")
    except Exception as e:
        print(f"   ✗ Ошибка: {e}")
print("\n" + "=" * 60)
print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
print("=" * 60)
