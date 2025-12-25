#!/bin/bash

# Скрипт для автоматической настройки БД в Docker
# Использование: ./setup_db.sh [--clear]

set -e  # Остановка при ошибке

echo "=========================================="
echo "Настройка базы данных платформы онлайн-курсов"
echo "=========================================="
echo ""


GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Проверка опций
CLEAR_DB=false
if [[ "$1" == "--clear" ]] || [[ "$1" == "-c" ]]; then
    CLEAR_DB=true
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Ошибка: docker-compose не установлен${NC}"
    exit 1
fi

# Переход в директорию со скриптами
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Функция очистки базы данных
clear_database() {
    echo -e "${YELLOW}Очистка базы данных...${NC}"
    
    # Удаление всех схем с каскадом (удаляет все таблицы, функции, триггеры и т.д.)
    docker exec ocp-db psql -U ocp -d online_courses <<EOF || true
DROP SCHEMA IF EXISTS core CASCADE;
DROP SCHEMA IF EXISTS learning CASCADE;
DROP SCHEMA IF EXISTS assessment CASCADE;
DROP SCHEMA IF EXISTS history CASCADE;
DROP SCHEMA IF EXISTS reports CASCADE;
EOF

    # Удаление всех ENUM типов
    docker exec ocp-db psql -U ocp -d online_courses <<EOF || true
DROP TYPE IF EXISTS user_role CASCADE;
DROP TYPE IF EXISTS enrollment_status CASCADE;
DROP TYPE IF EXISTS lesson_progress_status CASCADE;
DROP TYPE IF EXISTS submission_status CASCADE;
EOF

    echo -e "${GREEN}✓ База данных очищена${NC}"
    echo ""
}

echo -e "${YELLOW}1. Запуск контейнеров PostgreSQL...${NC}"
docker-compose up -d

echo -e "${YELLOW}2. Ожидание готовности БД...${NC}"
sleep 5

MAX_RETRIES=30
RETRY_COUNT=0
while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if docker exec ocp-db pg_isready -U ocp -d online_courses > /dev/null 2>&1; then
        echo -e "${GREEN}БД готова!${NC}"
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo -n "."
    sleep 1
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo -e "${RED}Ошибка: БД не готова после $MAX_RETRIES попыток${NC}"
    exit 1
fi

echo ""

# Очистка БД если запрошено
if [ "$CLEAR_DB" = true ]; then
    clear_database
fi

echo -e "${YELLOW}3. Создание структуры БД (scripts.sql)...${NC}"
if docker exec -i ocp-db psql -U ocp -d online_courses < scripts.sql; then
    echo -e "${GREEN}✓ Структура БД создана${NC}"
else
    echo -e "${RED}✗ Ошибка при создании структуры БД${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}4. Наполнение тестовыми данными (seed_data.sql)...${NC}"
if docker exec -i ocp-db psql -U ocp -d online_courses < seed_data.sql; then
    echo -e "${GREEN}✓ Тестовые данные загружены${NC}"
else
    echo -e "${RED}✗ Ошибка при загрузке данных${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}5. Проверка установки...${NC}"
echo "Проверка таблиц:"
docker exec ocp-db psql -U ocp -d online_courses -c "
SELECT 
    table_schema,
    COUNT(*) as tables_count
FROM information_schema.tables 
WHERE table_schema IN ('core', 'learning', 'assessment', 'history', 'reports')
GROUP BY table_schema
ORDER BY table_schema;
"

echo ""
echo "Проверка данных:"
docker exec ocp-db psql -U ocp -d online_courses -c "
SELECT 
    'Пользователи' as category, COUNT(*)::text as count FROM core.users
UNION ALL
SELECT 'Курсы', COUNT(*)::text FROM core.courses
UNION ALL
SELECT 'Зачисления', COUNT(*)::text FROM learning.course_enrollments
UNION ALL
SELECT 'Отправки', COUNT(*)::text FROM assessment.assignment_submissions;
"

echo ""
echo -e "${GREEN}=========================================="
echo "База данных успешно настроена!"
echo "==========================================${NC}"
echo ""
echo "Информация для подключения:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: online_courses"
echo "  Username: ocp"
echo "  Password: ocp"
echo ""
echo "pgAdmin доступен по адресу: http://localhost:8080"
echo ""
echo "Для подключения через psql:"
echo "  docker exec -it ocp-db psql -U ocp -d online_courses"
echo ""
echo "Для очистки и пересоздания БД используйте:"
echo "  ./setup_db.sh --clear"
echo ""

