#!/bin/bash
# Скрипт для запуска демонстрации триггеров

set -e

echo "=========================================="
echo "Запуск демонстрации триггеров"
echo "=========================================="
echo ""

# Проверка наличия контейнера
if ! docker ps --format "{{.Names}}" | grep -q "^ocp-db$"; then
    echo "❌ Ошибка: контейнер ocp-db не запущен"
    echo "Запустите: cd docs && docker-compose up -d"
    exit 1
fi

# Проверка готовности БД
if ! docker exec ocp-db pg_isready -U ocp -d online_courses > /dev/null 2>&1; then
    echo "❌ Ошибка: база данных не готова"
    exit 1
fi

echo "✅ Контейнер и база данных готовы"
echo ""

# Выполнение скрипта
# Копируем файл в контейнер и выполняем через \i для поддержки команд \echo
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker cp "${SCRIPT_DIR}/demo_triggers.sql" ocp-db:/tmp/demo_triggers.sql
docker exec ocp-db psql -U ocp -d online_courses -c "\i /tmp/demo_triggers.sql"
docker exec ocp-db rm /tmp/demo_triggers.sql

echo ""
echo "=========================================="
echo "Демонстрация завершена"
echo "=========================================="

