# Настройка Frontend

## Установка зависимостей

```bash
cd frontend
npm install
```

## Настройка CORS в Django

Для работы фронтенда с Django API нужно настроить CORS. Добавьте в `apps/settings.py`:

```python
INSTALLED_APPS = [
    # ... существующие приложения
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # Должен быть первым
    # ... остальные middleware
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

CORS_ALLOW_CREDENTIALS = True
```

И установите пакет:
```bash
uv add django-cors-headers
```

## Запуск

1. Запустите Django сервер:
```bash
uv run python manage.py runserver
```

2. В другом терминале запустите фронтенд:
```bash
cd frontend
npm run dev
```

Приложение будет доступно по адресу http://localhost:3000

## Структура страниц

- `/` - Главная страница
- `/courses` - Каталог курсов
- `/courses/:id` - Детали курса
- `/courses/:courseId/lessons/:lessonId` - Страница урока
- `/my-courses` - Мои курсы (требует авторизации)
- `/login` - Вход
- `/register` - Регистрация
- `/profile` - Профиль пользователя (требует авторизации)


