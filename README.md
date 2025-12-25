# Online Course Platform With SHAMAN

Платформа онлайн-курсов на Django с модульной архитектурой (`apps/*`) и поддержкой PostgreSQL. По умолчанию проект использует SQLite, но может работать с PostgreSQL через `DATABASE__DSN`.

## Требования
- Python >= 3.11
- [uv](https://docs.astral.sh/uv/) 
- Docker + Docker Compose v2

## Быстрый старт (локально, без Docker)
1. Установите зависимости:
   ```bash
   uv sync
   ```
2. При необходимости создайте файл `.env` в корне (можно скопировать `compose/web.env.example` и удалить строки, связанные с Docker). Без `DATABASE__DSN` проект использует SQLite.
3. Примените миграции:
   ```bash
   uv run python manage.py migrate
   ```
4. Запустите сервер разработки:
   ```bash
   uv run python manage.py runserver 0.0.0.0:8000
   ```

## Запуск в Docker
1. Подготовьте переменные окружения для контейнера:
   ```bash
   cp compose/web.env.example compose/web.env
   ```
2. Соберите и поднимите сервисы:
   ```bash
   docker compose -f compose/docker-compose.yml up -d --build
   ```
   Django будет доступен по адресу http://localhost:8000, PostgreSQL — на порту 5432, фронт http://localhost:3000 дока http://localhost:8000/api/docs

## Полезные команды разработки

### Через just (рекомендуется)
- `just help` - показать все доступные команды
- `just check` - выполнить все проверки (lint, format-check, type-check)
- `just fix` - автоматически исправить все проблемы (lint-fix + format)
- `just lint` - проверить код линтером
- `just format` - форматировать код
- `just type-check` - проверить типы
- `just test` - запустить тесты
- `just migrate` - применить миграции
- `just runserver` - запустить сервер разработки

### Прямые команды
- Применить миграции: `uv run python manage.py migrate`
- Создать суперпользователя: `uv run python manage.py createsuperuser`
- Запустить тесты: `uv run python manage.py test`
- Проверить стиль: `uv run ruff check`
- Форматировать код: `uv run ruff format`
- Статический анализ типов: `uv run mypy .`

## Структура
- `apps/` — Django-приложения и базовые модели (`core`, `accounts`)
- `compose/` — конфигурации Docker Compose и примеры окружений
- `docs/` — дополнительная документация, диаграммы и SQL-скрипты
- `pyproject.toml` — управление зависимостями и настройками инструментов

## Переменные окружения
- `DJANGO_DEBUG` — включает режим отладки (по умолчанию `True`)
- `DJANGO_ALLOWED_HOSTS` — список хостов через запятую
- `DJANGO_CSRF_TRUSTED_ORIGINS` — доверенные источники для CSRF
- `SECRET_KEY` — секретный ключ Django
- `DATABASE__DSN` — строка подключения к PostgreSQL (если отсутствует, используется SQLite)

## Дополнительно
- Dockerfile уже включает установку зависимостей через `uv` и запуск на порту `8000`.
- Для чистки зависимостей используйте `uv cache clean`.
- Перед коммитом рекомендуется запускать `uv run ruff check` и `uv run mypy .`.
