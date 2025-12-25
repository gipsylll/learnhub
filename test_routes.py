import json

import httpx

BASE_URL = "http://localhost:8000/api/accounts"
print("=" * 60)
print("ТЕСТИРОВАНИЕ РОУТОВ ACCOUNTS API")
print(f"Base URL: {BASE_URL}")
print("=" * 60)
client = httpx.Client()
print("\n1. ТЕСТ: POST /api/accounts/register/")
print("-" * 60)
register_data = {
    "username": "testuser",
    "email": "testuser@example.com",
    "role": "student",
    "first_name": "Test",
    "last_name": "User",
    "password": "TestPass123",
    "password2": "TestPass123",
}
try:
    response = client.post(f"{BASE_URL}/register/", json=register_data, headers={"Content-Type": "application/json"})
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 201:
        print("   ✓ Регистрация успешна")
        user_id = response.json()["user"]["id"]
    else:
        print("   ✗ Ошибка регистрации")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n2. ТЕСТ: POST /api/accounts/register/ (дубликат username)")
print("-" * 60)
duplicate_data = {
    "username": "testuser",
    "email": "different@example.com",
    "role": "student",
    "password": "TestPass123",
    "password2": "TestPass123",
}
try:
    response = client.post(f"{BASE_URL}/register/", json=duplicate_data, headers={"Content-Type": "application/json"})
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 400:
        print("   ✓ Дубликат username правильно отклонен")
    else:
        print("   ✗ Ошибка: должен быть 400")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n3. ТЕСТ: POST /api/accounts/register/ (несовпадающие пароли)")
print("-" * 60)
mismatch_data = {
    "username": "testuser2",
    "email": "testuser2@example.com",
    "role": "student",
    "password": "TestPass123",
    "password2": "DifferentPass123",
}
try:
    response = client.post(f"{BASE_URL}/register/", json=mismatch_data, headers={"Content-Type": "application/json"})
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 400:
        print("   ✓ Несовпадающие пароли правильно отклонены")
    else:
        print("   ✗ Ошибка: должен быть 400")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n4. ТЕСТ: POST /api/accounts/login/ (правильные данные)")
print("-" * 60)
login_data = {"username": "testuser", "password": "TestPass123"}
try:
    csrf_response = client.get("http://localhost:8000/api/accounts/login/")
    csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
    response = client.post(
        f"{BASE_URL}/login/", json=login_data, headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token}
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print("   ✓ Вход успешен")
        if "sessionid" in str(response.cookies):
            print("   ✓ Сессия создана")
    else:
        print("   ✗ Ошибка входа")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n5. ТЕСТ: POST /api/accounts/login/ (неправильные данные)")
print("-" * 60)
wrong_login_data = {"username": "testuser", "password": "WrongPassword"}
try:
    test_client = httpx.Client()
    response = test_client.post(
        f"{BASE_URL}/login/", json=wrong_login_data, headers={"Content-Type": "application/json"}
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code in (400, 401, 403):
        print("   ✓ Неправильные учетные данные правильно отклонены")
    else:
        print("   ✗ Ошибка: должен быть 400/401/403")
    test_client.close()
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n6. ТЕСТ: GET /api/accounts/profile/ (без аутентификации)")
print("-" * 60)
try:
    test_client = httpx.Client()
    response = test_client.get(f"{BASE_URL}/profile/", headers={"Content-Type": "application/json"})
    print(f"   Status Code: {response.status_code}")
    if response.content:
        print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 403:
        print("   ✓ Доступ без аутентификации правильно запрещен")
    else:
        print(f"   ⚠ Получен статус {response.status_code} (ожидался 403)")
    test_client.close()
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n7. ТЕСТ: GET /api/accounts/profile/ (с аутентификацией)")
print("-" * 60)
try:
    response = client.get(f"{BASE_URL}/profile/", headers={"Content-Type": "application/json"})
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print("   ✓ Профиль успешно получен")
        profile_data = response.json()["user"]
        print(f"   ✓ Username: {profile_data.get('username')}")
        print(f"   ✓ Email: {profile_data.get('email')}")
        print(f"   ✓ Profile exists: {'profile' in profile_data}")
    else:
        print("   ✗ Ошибка получения профиля")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n8. ТЕСТ: PATCH /api/accounts/profile/ (обновление)")
print("-" * 60)
update_data = {
    "display_name": "Test Display Name",
    "bio": "Test bio for user",
    "timezone": "Europe/Moscow",
    "language": "ru",
}
try:
    csrf_token = client.cookies.get("csrftoken", "") or ""
    if not csrf_token:
        csrf_response = client.get("http://localhost:8000/api/accounts/profile/")
        csrf_token = csrf_response.cookies.get("csrftoken", "") or ""
    response = client.patch(
        f"{BASE_URL}/profile/",
        json=update_data,
        headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
        follow_redirects=True,
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print("   ✓ Профиль успешно обновлен")
        updated_profile = response.json()["user"]["profile"]
        print(f"   ✓ Display Name: {updated_profile.get('display_name')}")
        print(f"   ✓ Bio: {updated_profile.get('bio')}")
        print(f"   ✓ Timezone: {updated_profile.get('timezone')}")
        print(f"   ✓ Language: {updated_profile.get('language')}")
    else:
        print("   ✗ Ошибка обновления профиля")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
print("\n9. ТЕСТ: PATCH /api/accounts/profile/ (частичное обновление)")
print("-" * 60)
partial_update = {"display_name": "Updated Display Name"}
try:
    csrf_token = client.cookies.get("csrftoken", "") or ""
    response = client.patch(
        f"{BASE_URL}/profile/",
        json=partial_update,
        headers={"Content-Type": "application/json", "X-CSRFToken": csrf_token},
        follow_redirects=True,
    )
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if response.status_code == 200:
        print("   ✓ Частичное обновление успешно")
        updated = response.json()["user"]["profile"]
        print(f"   ✓ Display Name обновлен: {updated.get('display_name')}")
        print(f"   ✓ Bio сохранен: {updated.get('bio')}")
    else:
        print("   ✗ Ошибка частичного обновления")
except Exception as e:
    print(f"   ✗ Ошибка: {e}")
client.close()
print("\n" + "=" * 60)
print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
print("=" * 60)
