-- ============================================
-- СКРИПТ НАПОЛНЕНИЯ БАЗЫ ДАННЫХ ТЕСТОВЫМИ ДАННЫМИ
-- ============================================

-- Установка пользователя для триггеров истории
SET LOCAL app.user_id = NULL;

-- ============================================
-- ПОЛЬЗОВАТЕЛИ
-- ============================================

-- Администраторы
INSERT INTO core.users (username, email, password_hash, first_name, last_name, role, is_active) VALUES
('admin1', 'admin1@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5K5', 'Иван', 'Админов', 'admin', true),
('admin2', 'admin2@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5K6', 'Петр', 'Админов', 'admin', true);

-- Преподаватели
INSERT INTO core.users (username, email, password_hash, first_name, last_name, role, is_active) VALUES
('instructor1', 'instructor1@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5K7', 'Анна', 'Преподавателева', 'instructor', true),
('instructor2', 'instructor2@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5K8', 'Сергей', 'Учительский', 'instructor', true),
('instructor3', 'instructor3@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5K9', 'Мария', 'Образовательная', 'instructor', true);

-- Рецензенты
INSERT INTO core.users (username, email, password_hash, first_name, last_name, role, is_active) VALUES
('reviewer1', 'reviewer1@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KA', 'Дмитрий', 'Рецензентов', 'reviewer', true),
('reviewer2', 'reviewer2@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KB', 'Елена', 'Проверяющая', 'reviewer', true);

-- Студенты
INSERT INTO core.users (username, email, password_hash, first_name, last_name, role, is_active) VALUES
('student1', 'student1@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KC', 'Алексей', 'Студентов', 'student', true),
('student2', 'student2@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KD', 'Ольга', 'Учащаяся', 'student', true),
('student3', 'student3@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KE', 'Николай', 'Обучающийся', 'student', true),
('student4', 'student4@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KF', 'Татьяна', 'Студентова', 'student', true),
('student5', 'student5@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqB5K5K5KG', 'Владимир', 'Учеников', 'student', true);

-- ============================================
-- КУРСЫ
-- ============================================

-- Базовые курсы
INSERT INTO core.courses (title, description, instructor_id, is_published, created_at) VALUES
('Введение в программирование', 'Базовый курс по основам программирования для начинающих', 
 (SELECT user_id FROM core.users WHERE username = 'instructor1'), true, NOW() - INTERVAL '30 days'),
('Основы баз данных', 'Изучение принципов работы с базами данных и SQL', 
 (SELECT user_id FROM core.users WHERE username = 'instructor2'), true, NOW() - INTERVAL '25 days'),
('Веб-разработка', 'Создание веб-приложений с использованием современных технологий', 
 (SELECT user_id FROM core.users WHERE username = 'instructor1'), true, NOW() - INTERVAL '20 days'),
('Продвинутое программирование', 'Углубленное изучение алгоритмов и структур данных', 
 (SELECT user_id FROM core.users WHERE username = 'instructor3'), false, NOW() - INTERVAL '15 days'),
('Машинное обучение', 'Введение в машинное обучение и искусственный интеллект', 
 (SELECT user_id FROM core.users WHERE username = 'instructor2'), true, NOW() - INTERVAL '10 days');

-- Предпосылки курсов
INSERT INTO core.course_prerequisites (course_id, required_course_id) VALUES
((SELECT course_id FROM core.courses WHERE title = 'Продвинутое программирование'),
 (SELECT course_id FROM core.courses WHERE title = 'Введение в программирование')),
((SELECT course_id FROM core.courses WHERE title = 'Веб-разработка'),
 (SELECT course_id FROM core.courses WHERE title = 'Введение в программирование')),
((SELECT course_id FROM core.courses WHERE title = 'Веб-разработка'),
 (SELECT course_id FROM core.courses WHERE title = 'Основы баз данных'));

-- ============================================
-- МОДУЛИ И УРОКИ
-- ============================================

-- Модули для курса "Введение в программирование"
INSERT INTO core.modules (course_id, title, description, order_number, is_mandatory) VALUES
((SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 'Основы программирования', 'Изучение базовых концепций', 1, true),
((SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 'Переменные и типы данных', 'Работа с данными', 2, true),
((SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 'Управляющие структуры', 'Условия и циклы', 3, true);

-- Уроки для модуля 1 курса "Введение в программирование"
INSERT INTO core.lessons (module_id, title, content, video_url, duration_minutes, order_number, is_mandatory) VALUES
((SELECT module_id FROM core.modules WHERE title = 'Основы программирования' AND order_number = 1),
 'Что такое программирование', 'Введение в мир программирования', 'https://example.com/video1', 30, 1, true),
((SELECT module_id FROM core.modules WHERE title = 'Основы программирования' AND order_number = 1),
 'Языки программирования', 'Обзор популярных языков', 'https://example.com/video2', 25, 2, true);

-- Уроки для модуля 2
INSERT INTO core.lessons (module_id, title, content, video_url, duration_minutes, order_number, is_mandatory) VALUES
((SELECT module_id FROM core.modules WHERE title = 'Переменные и типы данных' AND order_number = 2),
 'Переменные', 'Понятие переменной', 'https://example.com/video3', 20, 1, true),
((SELECT module_id FROM core.modules WHERE title = 'Переменные и типы данных' AND order_number = 2),
 'Типы данных', 'Числа, строки, булевы значения', 'https://example.com/video4', 35, 2, true);

-- Модули для курса "Основы баз данных"
INSERT INTO core.modules (course_id, title, description, order_number, is_mandatory) VALUES
((SELECT course_id FROM core.courses WHERE title = 'Основы баз данных'),
 'Введение в БД', 'Основные концепции баз данных', 1, true),
((SELECT course_id FROM core.courses WHERE title = 'Основы баз данных'),
 'SQL запросы', 'Изучение языка SQL', 2, true);

-- Уроки для курса "Основы баз данных"
INSERT INTO core.lessons (module_id, title, content, video_url, duration_minutes, order_number, is_mandatory) VALUES
((SELECT module_id FROM core.modules WHERE title = 'Введение в БД' AND order_number = 1),
 'Что такое БД', 'Основные понятия', 'https://example.com/video5', 40, 1, true),
((SELECT module_id FROM core.modules WHERE title = 'SQL запросы' AND order_number = 2),
 'SELECT запросы', 'Извлечение данных', 'https://example.com/video6', 45, 1, true);

-- ============================================
-- ЗАДАНИЯ
-- ============================================

INSERT INTO assessment.assignments (lesson_id, title, description, due_date, max_score, is_mandatory) VALUES
((SELECT lesson_id FROM core.lessons WHERE title = 'Что такое программирование'),
 'Практическое задание 1', 'Напишите программу Hello World', NOW() + INTERVAL '7 days', 100, true),
((SELECT lesson_id FROM core.lessons WHERE title = 'Переменные'),
 'Практическое задание 2', 'Работа с переменными', NOW() + INTERVAL '10 days', 100, true),
((SELECT lesson_id FROM core.lessons WHERE title = 'Что такое БД'),
 'Практическое задание 3', 'Создание простой БД', NOW() + INTERVAL '5 days', 100, true),
((SELECT lesson_id FROM core.lessons WHERE title = 'SELECT запросы'),
 'Практическое задание 4', 'Написание SQL запросов', NOW() + INTERVAL '8 days', 100, true);

-- ============================================
-- ЗАЧИСЛЕНИЯ
-- ============================================

-- Зачисления студентов на курсы
INSERT INTO learning.course_enrollments (student_id, course_id, enrolled_at, status) VALUES
((SELECT user_id FROM core.users WHERE username = 'student1'),
 (SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 NOW() - INTERVAL '20 days', 'active'),
((SELECT user_id FROM core.users WHERE username = 'student1'),
 (SELECT course_id FROM core.courses WHERE title = 'Основы баз данных'),
 NOW() - INTERVAL '15 days', 'active'),
((SELECT user_id FROM core.users WHERE username = 'student2'),
 (SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 NOW() - INTERVAL '18 days', 'completed'),
((SELECT user_id FROM core.users WHERE username = 'student2'),
 (SELECT course_id FROM core.courses WHERE title = 'Веб-разработка'),
 NOW() - INTERVAL '12 days', 'active'),
((SELECT user_id FROM core.users WHERE username = 'student3'),
 (SELECT course_id FROM core.courses WHERE title = 'Основы баз данных'),
 NOW() - INTERVAL '10 days', 'active'),
((SELECT user_id FROM core.users WHERE username = 'student4'),
 (SELECT course_id FROM core.courses WHERE title = 'Введение в программирование'),
 NOW() - INTERVAL '8 days', 'active'),
((SELECT user_id FROM core.users WHERE username = 'student5'),
 (SELECT course_id FROM core.courses WHERE title = 'Машинное обучение'),
 NOW() - INTERVAL '5 days', 'active');

-- Обновление финальных оценок для завершенных курсов
UPDATE learning.course_enrollments 
SET final_grade = 85.5, completion_date = NOW() - INTERVAL '2 days'
WHERE enrollment_id = (SELECT enrollment_id FROM learning.course_enrollments ce
                       JOIN core.users u ON ce.student_id = u.user_id
                       JOIN core.courses c ON ce.course_id = c.course_id
                       WHERE u.username = 'student2' AND c.title = 'Введение в программирование');

-- ============================================
-- ПРОГРЕСС ПО УРОКАМ
-- ============================================

INSERT INTO learning.lesson_progress (enrollment_id, lesson_id, status, started_at, completed_at, time_spent_minutes) VALUES
-- Студент 1, курс "Введение в программирование"
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student1' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Что такое программирование'),
 'completed', NOW() - INTERVAL '18 days', NOW() - INTERVAL '17 days', 30),
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student1' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Языки программирования'),
 'in_progress', NOW() - INTERVAL '15 days', NULL, 15),
-- Студент 2, курс "Введение в программирование" (завершен)
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student2' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Что такое программирование'),
 'completed', NOW() - INTERVAL '16 days', NOW() - INTERVAL '15 days', 30),
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student2' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Языки программирования'),
 'completed', NOW() - INTERVAL '14 days', NOW() - INTERVAL '13 days', 25),
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student2' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Переменные'),
 'completed', NOW() - INTERVAL '12 days', NOW() - INTERVAL '11 days', 20),
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student2' AND c.title = 'Введение в программирование'),
 (SELECT lesson_id FROM core.lessons WHERE title = 'Типы данных'),
 'completed', NOW() - INTERVAL '10 days', NOW() - INTERVAL '9 days', 35);

-- ============================================
-- ОТПРАВКИ ЗАДАНИЙ
-- ============================================

INSERT INTO assessment.assignment_submissions (
    assignment_id, student_id, submitted_at, content, status, score, feedback, reviewed_by, reviewed_at
) VALUES
((SELECT assignment_id FROM assessment.assignments WHERE title = 'Практическое задание 1'),
 (SELECT user_id FROM core.users WHERE username = 'student1'),
 NOW() - INTERVAL '5 days', 'Решение задания', 'graded', 85.0, 'Хорошая работа', 
 (SELECT user_id FROM core.users WHERE username = 'reviewer1'), NOW() - INTERVAL '4 days'),
((SELECT assignment_id FROM assessment.assignments WHERE title = 'Практическое задание 1'),
 (SELECT user_id FROM core.users WHERE username = 'student2'),
 NOW() - INTERVAL '6 days', 'Решение задания', 'graded', 92.5, 'Отличная работа!', 
 (SELECT user_id FROM core.users WHERE username = 'reviewer1'), NOW() - INTERVAL '5 days'),
((SELECT assignment_id FROM assessment.assignments WHERE title = 'Практическое задание 2'),
 (SELECT user_id FROM core.users WHERE username = 'student2'),
 NOW() - INTERVAL '3 days', 'Решение задания', 'graded', 88.0, 'Хорошо выполнено', 
 (SELECT user_id FROM core.users WHERE username = 'reviewer2'), NOW() - INTERVAL '2 days'),
((SELECT assignment_id FROM assessment.assignments WHERE title = 'Практическое задание 3'),
 (SELECT user_id FROM core.users WHERE username = 'student3'),
 NOW() - INTERVAL '2 days', 'Решение задания', 'submitted', NULL, NULL, NULL, NULL);

-- ============================================
-- СЕРТИФИКАТЫ
-- ============================================

-- Выдача сертификата студенту 2 за завершение курса
INSERT INTO learning.certificates (enrollment_id, certificate_number, issued_at, certificate_url) VALUES
((SELECT enrollment_id FROM learning.course_enrollments ce
  JOIN core.users u ON ce.student_id = u.user_id
  JOIN core.courses c ON ce.course_id = c.course_id
  WHERE u.username = 'student2' AND c.title = 'Введение в программирование' AND ce.status = 'completed'),
 'CERT-2024-001', NOW() - INTERVAL '1 day', 
 'https://platform.example.com/certificates/CERT-2024-001');

-- ============================================
-- ПРОВЕРКА ДАННЫХ
-- ============================================

-- Вывод статистики
SELECT 'Пользователи' as category, COUNT(*) as count FROM core.users
UNION ALL
SELECT 'Курсы', COUNT(*) FROM core.courses
UNION ALL
SELECT 'Модули', COUNT(*) FROM core.modules
UNION ALL
SELECT 'Уроки', COUNT(*) FROM core.lessons
UNION ALL
SELECT 'Задания', COUNT(*) FROM assessment.assignments
UNION ALL
SELECT 'Зачисления', COUNT(*) FROM learning.course_enrollments
UNION ALL
SELECT 'Прогресс', COUNT(*) FROM learning.lesson_progress
UNION ALL
SELECT 'Отправки', COUNT(*) FROM assessment.assignment_submissions
UNION ALL
SELECT 'Сертификаты', COUNT(*) FROM learning.certificates;

