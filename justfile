# Переменные
python := "uv run python"
ruff := "uv run ruff"
mypy := "uv run mypy"
manage := "{{python}} manage.py"

# Основные команды
default:
    @just --list

help: ## Показать справку по командам
    @just --list

lint: ## Проверить код линтером (ruff check)
    @echo "Запуск ruff check..."
    {{ruff}} check .

lint-fix: ## Автоматически исправить ошибки линтера
    @echo "Исправление ошибок ruff..."
    {{ruff}} check . --fix

format: ## Форматировать код (ruff format)
    @echo "Форматирование кода..."
    {{ruff}} format .

format-check: ## Проверить форматирование без изменений
    @echo "Проверка форматирования..."
    {{ruff}} format . --check

type-check: ## Проверить типы (mypy)
    @echo "Запуск mypy..."
    {{mypy}} .

check: lint format-check type-check ## Выполнить все проверки (lint, format-check, type-check)
    @echo "Все проверки завершены!"

fix: lint-fix format ## Автоматически исправить все проблемы (lint-fix + format)
    @echo "Все исправления применены!"

all: fix type-check ## Выполнить все проверки и исправления
    @echo "Все проверки и исправления завершены!"

clean: ## Очистить кэш Python и временные файлы
    @echo "Очистка кэша..."
    find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    find . -type f -name "*.pyo" -delete 2>/dev/null || true
    find . -type f -name ".mypy_cache" -exec rm -r {} + 2>/dev/null || true
    find . -type d -name ".ruff_cache" -exec rm -r {} + 2>/dev/null || true
    @echo "Очистка завершена!"

# Команды для разработки
test: ## Запустить тесты
    @echo "Запуск тестов..."
    uv run pytest

migrate: ## Применить миграции
    @echo "Применение миграций..."
    {{python}} manage.py migrate

makemigrations: ## Создать миграции
    @echo "Создание миграций..."
    {{python}} manage.py makemigrations

runserver: ## Запустить сервер разработки
    @echo "Запуск сервера разработки..."
    {{python}} manage.py runserver

# Проверка конкретных директорий
lint-apps: ## Проверить только apps/
    @echo "Проверка apps/..."
    {{ruff}} check apps/

type-check-apps: ## Проверить типы только в apps/
    @echo "Проверка типов в apps/..."
    {{mypy}} apps/

docstrings: ## Проверить docstrings (pydocstyle через ruff)
    @echo "Проверка docstrings..."
    {{ruff}} check . --select D

docstrings-fix: ## Автоматически исправить некоторые проблемы с docstrings
    @echo "Исправление docstrings..."
    {{ruff}} check . --select D --fix

docstrings-script: ## Запустить скрипт проверки docstrings
    @echo "Запуск скрипта проверки docstrings..."
    {{python}} scripts/check_docstrings.py

remove-docstrings: ## Удалить все docstrings из проекта
    @echo "Удаление всех docstrings..."
    @echo "ВНИМАНИЕ: Это действие необратимо!"
    {{python}} scripts/remove_docstrings.py

# Docker команды
docker-build: ## Пересобрать Docker образ
    @echo "Пересборка Docker образа..."
    cd compose && docker compose build --no-cache web

docker-up: ## Запустить Docker контейнеры
    @echo "Запуск Docker контейнеров..."
    cd compose && docker-compose up -d

docker-down: ## Остановить Docker контейнеры
    @echo "Остановка Docker контейнеров..."
    cd compose && docker-compose down

docker-restart: docker-down docker-build docker-up ## Пересобрать и перезапустить Docker
    @echo "Docker контейнеры пересобраны и перезапущены!"

docker-logs: ## Показать логи Docker контейнеров
    cd compose && docker-compose logs -f web

seed-data: ## Создать тестовые данные (курсы, модули, уроки, пользователей)
    @echo "Создание тестовых данных..."
    cd compose && docker-compose exec web python /app/scripts/seed_data.py

dev: ## Запустить бэкенд в Docker Compose, затем фронтенд
    @echo "Запуск бэкенда в Docker Compose..."
    cd compose && docker-compose up -d
    @echo "Ожидание готовности бэкенда..."
    sleep 2
    @echo "Запуск фронтенда..."
    cd frontend && npm run dev

