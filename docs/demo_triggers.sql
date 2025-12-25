-- ============================================
-- СКРИПТ ДЕМОНСТРАЦИИ РАБОТЫ ТРИГГЕРОВ
-- ============================================

-- Этот скрипт демонстрирует работу всех триггеров системы,
-- включая генерацию исключительных ситуаций

\echo '========================================'
\echo 'ДЕМОНСТРАЦИЯ ТРИГГЕРОВ ИСТОРИИ ИЗМЕНЕНИЙ'
\echo '========================================'
\echo ''

-- ============================================
-- 1. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ COURSES
-- ============================================

\echo '1. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ COURSES'
\echo '--------------------------------------------'

-- Установка пользователя для истории (симуляция действия от имени пользователя)
DO $$
DECLARE
    v_user_id INT;
BEGIN
    SELECT user_id INTO v_user_id FROM core.users WHERE username = 'instructor1' LIMIT 1;
    PERFORM set_config('app.user_id', COALESCE(v_user_id::text, ''), false);
END $$;

\echo '1.1. Вставка нового курса (INSERT)'
\echo 'Перед вставкой:'
SELECT COUNT(*) as "Записей в истории" FROM history.course_history;

INSERT INTO core.courses (title, description, instructor_id, is_published)
VALUES ('Новый тестовый курс', 'Описание тестового курса', 
        (SELECT user_id FROM core.users WHERE username = 'instructor1'), false);

\echo 'После вставки:'
SELECT history_id, course_id, action_type, new_title, changed_at, changed_by
FROM history.course_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '1.2. Обновление курса (UPDATE)'
\echo 'Перед обновлением:'
SELECT course_id, title, is_published FROM core.courses WHERE title = 'Новый тестовый курс';

UPDATE core.courses 
SET title = 'Обновленный тестовый курс', is_published = true
WHERE title = 'Новый тестовый курс';

\echo 'После обновления:'
SELECT history_id, course_id, action_type, old_title, new_title, 
       old_is_published, new_is_published, changed_at
FROM history.course_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '1.3. Удаление курса (DELETE)'
DELETE FROM core.courses WHERE title = 'Обновленный тестовый курс';

\echo 'После удаления:'
SELECT history_id, course_id, action_type, old_title, changed_at
FROM history.course_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '1.4. Просмотр полной истории изменений курса'
SELECT 
    ch.history_id,
    ch.action_type,
    ch.old_title,
    ch.new_title,
    ch.old_is_published,
    ch.new_is_published,
    ch.changed_at,
    u.username as changed_by_user
FROM history.course_history ch
LEFT JOIN core.users u ON ch.changed_by = u.user_id
ORDER BY ch.history_id DESC
LIMIT 5;

\echo ''
\echo '========================================'
\echo ''

-- ============================================
-- 2. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ COURSE_ENROLLMENTS
-- ============================================

\echo '2. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ COURSE_ENROLLMENTS'
\echo '------------------------------------------------------'

DO $$
DECLARE
    v_user_id INT;
BEGIN
    SELECT user_id INTO v_user_id FROM core.users WHERE username = 'instructor1' LIMIT 1;
    PERFORM set_config('app.user_id', COALESCE(v_user_id::text, ''), false);
END $$;

\echo '2.1. Обновление финальной оценки (UPDATE)'
\echo 'Перед обновлением:'
SELECT enrollment_id, student_id, course_id, final_grade, status 
FROM learning.course_enrollments 
WHERE enrollment_id = (
    SELECT enrollment_id FROM learning.course_enrollments ce
    JOIN core.users u ON ce.student_id = u.user_id
    WHERE u.username = 'student1'
    LIMIT 1
);

-- Получаем enrollment_id для теста
DO $$
DECLARE
    v_enrollment_id INT;
BEGIN
    SELECT enrollment_id INTO v_enrollment_id
    FROM learning.course_enrollments ce
    JOIN core.users u ON ce.student_id = u.user_id
    WHERE u.username = 'student1'
    LIMIT 1;
    
    UPDATE learning.course_enrollments 
    SET final_grade = 90.5, status = 'completed'
    WHERE enrollment_id = v_enrollment_id;
END $$;

\echo 'После обновления оценки:'
SELECT history_id, enrollment_id, action_type, old_final_grade, new_final_grade,
       old_status, new_status, changed_at, changed_by
FROM history.grade_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '2.2. Обновление без изменения оценки (не должно создавать запись)'
\echo 'Записей в истории до обновления:'
SELECT COUNT(*) as "Записей в истории" FROM history.grade_history;

DO $$
DECLARE
    v_enrollment_id INT;
    v_count_before INT;
    v_count_after INT;
BEGIN
    SELECT enrollment_id INTO v_enrollment_id
    FROM learning.course_enrollments ce
    JOIN core.users u ON ce.student_id = u.user_id
    WHERE u.username = 'student1'
    LIMIT 1;
    
    SELECT COUNT(*) INTO v_count_before FROM history.grade_history;
    
    -- Обновление без изменения оценки или статуса
    UPDATE learning.course_enrollments 
    SET completion_date = NOW()
    WHERE enrollment_id = v_enrollment_id;
    
    SELECT COUNT(*) INTO v_count_after FROM history.grade_history;
    
    IF v_count_before = v_count_after THEN
        RAISE NOTICE 'Триггер работает корректно: запись не создана при обновлении без изменения оценки';
    ELSE
        RAISE NOTICE 'Внимание: создана лишняя запись в истории';
    END IF;
END $$;

\echo ''
\echo '========================================'
\echo ''

-- ============================================
-- 3. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ ASSIGNMENT_SUBMISSIONS
-- ============================================

\echo '3. ДЕМОНСТРАЦИЯ ТРИГГЕРА НА ТАБЛИЦУ ASSIGNMENT_SUBMISSIONS'
\echo '----------------------------------------------------------'

DO $$
DECLARE
    v_user_id INT;
BEGIN
    SELECT user_id INTO v_user_id FROM core.users WHERE username = 'reviewer1' LIMIT 1;
    PERFORM set_config('app.user_id', COALESCE(v_user_id::text, ''), false);
END $$;

\echo '3.1. Обновление оценки задания (UPDATE)'
\echo 'Перед обновлением:'
SELECT submission_id, assignment_id, student_id, status, score 
FROM assessment.assignment_submissions 
WHERE status = 'submitted'
LIMIT 1;

-- Обновление оценки
DO $$
DECLARE
    v_submission_id INT;
BEGIN
    SELECT submission_id INTO v_submission_id
    FROM assessment.assignment_submissions 
    WHERE status = 'submitted'
    LIMIT 1;
    
    UPDATE assessment.assignment_submissions
    SET score = 75.0, status = 'graded',
        feedback = 'Хорошая работа, но есть что улучшить',
        reviewed_by = (SELECT user_id FROM core.users WHERE username = 'reviewer1' LIMIT 1),
        reviewed_at = NOW()
    WHERE submission_id = v_submission_id;
END $$;

\echo 'После обновления оценки:'
SELECT history_id, submission_id, action_type, old_score, new_score,
       old_status, new_status, changed_at, changed_by
FROM history.submission_score_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '3.2. Изменение только статуса без изменения оценки'
DO $$
DECLARE
    v_submission_id INT;
BEGIN
    SELECT submission_id INTO v_submission_id
    FROM assessment.assignment_submissions 
    WHERE status = 'graded'
    LIMIT 1;
    
    UPDATE assessment.assignment_submissions
    SET status = 'resubmitted'
    WHERE submission_id = v_submission_id;
END $$;

\echo 'После изменения статуса:'
SELECT history_id, submission_id, action_type, old_score, new_score,
       old_status, new_status, changed_at
FROM history.submission_score_history
ORDER BY history_id DESC
LIMIT 1;

\echo ''
\echo '========================================'
\echo ''

-- ============================================
-- 4. ГЕНЕРАЦИЯ ИСКЛЮЧИТЕЛЬНЫХ СИТУАЦИЙ
-- ============================================

\echo '4. ГЕНЕРАЦИЯ ИСКЛЮЧИТЕЛЬНЫХ СИТУАЦИЙ'
\echo '-------------------------------------'

\echo '4.1. Попытка вставки с некорректным user_id в истории'
\echo 'Попытка вставить запись с несуществующим user_id:'

-- Создание функции для демонстрации исключения
CREATE OR REPLACE FUNCTION demo_invalid_user_id()
RETURNS VOID AS $$
BEGIN
    BEGIN
        INSERT INTO history.course_history (
            course_id, changed_at, changed_by, action_type, new_title
        ) VALUES (
            999, NOW(), 99999, 'INSERT', 'Тест'
        );
        RAISE NOTICE 'Ошибка: запись должна была быть отклонена';
    EXCEPTION
        WHEN foreign_key_violation THEN
            RAISE NOTICE 'Исключение перехвачено: нарушение внешнего ключа (ожидаемое поведение)';
    END;
END;
$$ LANGUAGE plpgsql;

SELECT demo_invalid_user_id();

\echo ''
\echo '4.2. Попытка вставки с некорректным action_type'
\echo 'Попытка вставить запись с недопустимым action_type:'

DO $$
BEGIN
    BEGIN
        INSERT INTO history.course_history (
            course_id, changed_at, changed_by, action_type, new_title
        ) VALUES (
            (SELECT course_id FROM core.courses LIMIT 1), 
            NOW(), 
            (SELECT user_id FROM core.users LIMIT 1), 
            'INVALID_ACTION', 
            'Тест'
        );
        RAISE NOTICE 'Ошибка: запись должна была быть отклонена';
    EXCEPTION
        WHEN check_violation THEN
            RAISE NOTICE 'Исключение перехвачено: нарушение ограничения CHECK (ожидаемое поведение)';
    END;
END $$;

\echo ''
\echo '4.3. Демонстрация работы триггера при массовом обновлении'
\echo 'Обновление нескольких курсов одновременно:'

DO $$
DECLARE
    v_user_id INT;
BEGIN
    SELECT user_id INTO v_user_id FROM core.users WHERE username = 'admin1' LIMIT 1;
    PERFORM set_config('app.user_id', COALESCE(v_user_id::text, ''), false);
END $$;

SELECT COUNT(*) as "Записей в истории до массового обновления" 
FROM history.course_history;

UPDATE core.courses 
SET is_published = true
WHERE is_published = false
AND course_id IN (SELECT course_id FROM core.courses LIMIT 2);

SELECT COUNT(*) as "Записей в истории после массового обновления" 
FROM history.course_history;

\echo 'Просмотр созданных записей:'
SELECT history_id, course_id, action_type, old_is_published, new_is_published, changed_at
FROM history.course_history
ORDER BY history_id DESC
LIMIT 2;

\echo ''
\echo '========================================'
\echo ''

-- ============================================
-- 5. ПРОВЕРКА ЦЕЛОСТНОСТИ ДАННЫХ
-- ============================================

\echo '5. ПРОВЕРКА ЦЕЛОСТНОСТИ ДАННЫХ'
\echo '-------------------------------'

\echo '5.1. Проверка соответствия записей в истории реальным данным'
SELECT 
    'Курсы' as table_name,
    COUNT(DISTINCT c.course_id) as "Всего курсов",
    COUNT(DISTINCT ch.course_id) as "Курсов в истории",
    COUNT(*) as "Всего записей в истории"
FROM core.courses c
LEFT JOIN history.course_history ch ON c.course_id = ch.course_id;

\echo ''
\echo '5.2. Проверка наличия записей для всех критических изменений'
SELECT 
    'Оценки зачислений' as category,
    COUNT(DISTINCT ce.enrollment_id) as "Всего зачислений с оценками",
    COUNT(DISTINCT gh.enrollment_id) as "Зачислений в истории",
    COUNT(*) as "Всего записей в истории"
FROM learning.course_enrollments ce
LEFT JOIN history.grade_history gh ON ce.enrollment_id = gh.enrollment_id
WHERE ce.final_grade IS NOT NULL;

\echo ''
\echo '5.3. Статистика по типам действий в истории курсов'
SELECT 
    action_type,
    COUNT(*) as "Количество",
    MIN(changed_at) as "Первое изменение",
    MAX(changed_at) as "Последнее изменение"
FROM history.course_history
GROUP BY action_type
ORDER BY action_type;

\echo ''
\echo '========================================'
\echo 'ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА'
\echo '========================================'

-- Очистка тестовых функций
DROP FUNCTION IF EXISTS demo_invalid_user_id();

