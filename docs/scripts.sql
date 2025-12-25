-- ENUM: роли пользователей
CREATE TYPE user_role AS ENUM ('student', 'instructor', 'reviewer', 'admin');

-- ENUM: статус зачисления
CREATE TYPE enrollment_status AS ENUM ('active', 'completed', 'dropped');

-- ENUM: статус прогресса по уроку
CREATE TYPE lesson_progress_status AS ENUM ('not_started', 'in_progress', 'completed', 'abandoned');

-- ENUM: статус отправки задания
CREATE TYPE submission_status AS ENUM ('submitted', 'graded', 'resubmitted', 'rejected');

-- Таблица пользователей 
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    role user_role NOT NULL DEFAULT 'student',  
    created_at TIMESTAMPTZ DEFAULT NOW(),
    is_active BOOLEAN DEFAULT true,
    avatar_s3_bucket VARCHAR(63),
    avatar_s3_object_key VARCHAR(1024),

    CONSTRAINT avatar_s3_check CHECK (
        (avatar_s3_bucket IS NULL AND avatar_s3_object_key IS NULL) OR
        (avatar_s3_bucket IS NOT NULL AND avatar_s3_object_key IS NOT NULL)
    )
);

-- Курсы
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    instructor_id INT REFERENCES users(user_id) ON DELETE SET NULL,
    is_published BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Предпосылки курсов
CREATE TABLE course_prerequisites (
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    required_course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    PRIMARY KEY (course_id, required_course_id),
    CHECK (course_id != required_course_id)
);

-- Модули
CREATE TABLE modules (
    module_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    order_number INT NOT NULL,
    is_mandatory BOOLEAN DEFAULT true,
    UNIQUE (course_id, order_number)
);

-- Уроки
CREATE TABLE lessons (
    lesson_id SERIAL PRIMARY KEY,
    module_id INT NOT NULL REFERENCES modules(module_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    video_url VARCHAR(500),
    duration_minutes INT,
    order_number INT NOT NULL,
    is_mandatory BOOLEAN DEFAULT true,
    UNIQUE (module_id, order_number)
);

-- Зачисления студентов на курсы
CREATE TABLE course_enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    enrolled_at TIMESTAMPTZ DEFAULT NOW(),
    status enrollment_status DEFAULT 'active',
    completion_date TIMESTAMPTZ,
    final_grade DECIMAL(5,2) CHECK (final_grade IS NULL OR (final_grade >= 0 AND final_grade <= 100)),
    UNIQUE (student_id, course_id)
);

-- Прогресс по урокам 
CREATE TABLE lesson_progress (
    enrollment_id INT NOT NULL REFERENCES course_enrollments(enrollment_id) ON DELETE CASCADE,
    lesson_id INT NOT NULL REFERENCES lessons(lesson_id) ON DELETE CASCADE,
    status lesson_progress_status DEFAULT 'not_started',
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    time_spent_minutes INT DEFAULT 0,
    PRIMARY KEY (enrollment_id, lesson_id)
);

-- Домашние задания
CREATE TABLE assignments (
    assignment_id SERIAL PRIMARY KEY,
    lesson_id INT NOT NULL REFERENCES lessons(lesson_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    due_date TIMESTAMPTZ,
    max_score DECIMAL(5,2) NOT NULL CHECK (max_score > 0),
    is_mandatory BOOLEAN DEFAULT true
);

-- Решения заданий
CREATE TABLE assignment_submissions (
    submission_id SERIAL PRIMARY KEY,
    assignment_id INT NOT NULL REFERENCES assignments(assignment_id) ON DELETE CASCADE,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    submitted_at TIMESTAMPTZ DEFAULT NOW(),
    content TEXT,
    s3_bucket VARCHAR(63),          
    s3_object_key VARCHAR(1024),   
    status submission_status DEFAULT 'submitted',
    score DECIMAL(5,2) CHECK (score IS NULL OR score >= 0),
    feedback TEXT,
    reviewed_by INT REFERENCES users(user_id) ON DELETE SET NULL,
    reviewed_at TIMESTAMPTZ,
    CONSTRAINT s3_location_check CHECK (
        (s3_bucket IS NULL AND s3_object_key IS NULL) OR
        (s3_bucket IS NOT NULL AND s3_object_key IS NOT NULL)
    )
);

-- Сертификаты
CREATE TABLE certificates (
    certificate_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL UNIQUE REFERENCES course_enrollments(enrollment_id) ON DELETE CASCADE,
    certificate_number VARCHAR(50) NOT NULL UNIQUE,
    issued_at TIMESTAMPTZ DEFAULT NOW(),
    certificate_url VARCHAR(500)
);

-- ============================================
-- РАЗДЕЛЕНИЕ НА СХЕМЫ
-- ============================================

-- Создание схем для разделения бизнес-контекстов
CREATE SCHEMA IF NOT EXISTS core;      -- Основные сущности (пользователи, курсы)
CREATE SCHEMA IF NOT EXISTS learning;  -- Обучение (зачисления, прогресс)
CREATE SCHEMA IF NOT EXISTS assessment; -- Оценка (задания, отправки)
CREATE SCHEMA IF NOT EXISTS history;   -- История изменений
CREATE SCHEMA IF NOT EXISTS reports;  -- Отчеты и представления

-- Перемещение таблиц в соответствующие схемы
ALTER TABLE users SET SCHEMA core;
ALTER TABLE courses SET SCHEMA core;
ALTER TABLE course_prerequisites SET SCHEMA core;
ALTER TABLE modules SET SCHEMA core;
ALTER TABLE lessons SET SCHEMA core;

ALTER TABLE course_enrollments SET SCHEMA learning;
ALTER TABLE lesson_progress SET SCHEMA learning;
ALTER TABLE certificates SET SCHEMA learning;

ALTER TABLE assignments SET SCHEMA assessment;
ALTER TABLE assignment_submissions SET SCHEMA assessment;

-- ============================================
-- ТАБЛИЦЫ ИСТОРИИ ИЗМЕНЕНИЙ
-- ============================================

-- История изменений курсов (критически важные данные)
CREATE TABLE history.course_history (
    history_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL,
    changed_at TIMESTAMPTZ DEFAULT NOW(),
    changed_by INT REFERENCES core.users(user_id) ON DELETE SET NULL,
    action_type VARCHAR(20) NOT NULL CHECK (action_type IN ('INSERT', 'UPDATE', 'DELETE')),
    old_title VARCHAR(200),
    new_title VARCHAR(200),
    old_description TEXT,
    new_description TEXT,
    old_instructor_id INT,
    new_instructor_id INT,
    old_is_published BOOLEAN,
    new_is_published BOOLEAN
);

-- История изменений оценок (критически важные данные)
CREATE TABLE history.grade_history (
    history_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL,
    changed_at TIMESTAMPTZ DEFAULT NOW(),
    changed_by INT REFERENCES core.users(user_id) ON DELETE SET NULL,
    action_type VARCHAR(20) NOT NULL CHECK (action_type IN ('INSERT', 'UPDATE', 'DELETE')),
    old_final_grade DECIMAL(5,2),
    new_final_grade DECIMAL(5,2),
    old_status enrollment_status,
    new_status enrollment_status
);

-- История изменений оценок заданий
CREATE TABLE history.submission_score_history (
    history_id SERIAL PRIMARY KEY,
    submission_id INT NOT NULL,
    changed_at TIMESTAMPTZ DEFAULT NOW(),
    changed_by INT REFERENCES core.users(user_id) ON DELETE SET NULL,
    action_type VARCHAR(20) NOT NULL CHECK (action_type IN ('INSERT', 'UPDATE', 'DELETE')),
    old_score DECIMAL(5,2),
    new_score DECIMAL(5,2),
    old_status submission_status,
    new_status submission_status
);

-- ============================================
-- ТРИГГЕРЫ ДЛЯ ИСТОРИИ ИЗМЕНЕНИЙ
-- ============================================

-- Функция для логирования изменений курсов
CREATE OR REPLACE FUNCTION history.log_course_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO history.course_history (
            course_id, changed_at, changed_by, action_type,
            new_title, new_description, new_instructor_id, new_is_published
        ) VALUES (
            NEW.course_id, NOW(), current_setting('app.user_id', true)::INT, 'INSERT',
            NEW.title, NEW.description, NEW.instructor_id, NEW.is_published
        );
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO history.course_history (
            course_id, changed_at, changed_by, action_type,
            old_title, new_title, old_description, new_description,
            old_instructor_id, new_instructor_id, old_is_published, new_is_published
        ) VALUES (
            NEW.course_id, NOW(), current_setting('app.user_id', true)::INT, 'UPDATE',
            OLD.title, NEW.title, OLD.description, NEW.description,
            OLD.instructor_id, NEW.instructor_id, OLD.is_published, NEW.is_published
        );
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO history.course_history (
            course_id, changed_at, changed_by, action_type,
            old_title, old_description, old_instructor_id, old_is_published
        ) VALUES (
            OLD.course_id, NOW(), current_setting('app.user_id', true)::INT, 'DELETE',
            OLD.title, OLD.description, OLD.instructor_id, OLD.is_published
        );
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Триггер на таблицу courses
CREATE TRIGGER course_history_trigger
    AFTER INSERT OR UPDATE OR DELETE ON core.courses
    FOR EACH ROW EXECUTE FUNCTION history.log_course_changes();

-- Функция для логирования изменений оценок зачисления
CREATE OR REPLACE FUNCTION history.log_grade_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND (
        OLD.final_grade IS DISTINCT FROM NEW.final_grade OR
        OLD.status IS DISTINCT FROM NEW.status
    ) THEN
        INSERT INTO history.grade_history (
            enrollment_id, changed_at, changed_by, action_type,
            old_final_grade, new_final_grade, old_status, new_status
        ) VALUES (
            NEW.enrollment_id, NOW(), current_setting('app.user_id', true)::INT, 'UPDATE',
            OLD.final_grade, NEW.final_grade, OLD.status, NEW.status
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Триггер на таблицу course_enrollments
CREATE TRIGGER grade_history_trigger
    AFTER UPDATE ON learning.course_enrollments
    FOR EACH ROW EXECUTE FUNCTION history.log_grade_changes();

-- Функция для логирования изменений оценок заданий
CREATE OR REPLACE FUNCTION history.log_submission_score_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND (
        OLD.score IS DISTINCT FROM NEW.score OR
        OLD.status IS DISTINCT FROM NEW.status
    ) THEN
        INSERT INTO history.submission_score_history (
            submission_id, changed_at, changed_by, action_type,
            old_score, new_score, old_status, new_status
        ) VALUES (
            NEW.submission_id, NOW(), current_setting('app.user_id', true)::INT, 'UPDATE',
            OLD.score, NEW.score, OLD.status, NEW.status
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Триггер на таблицу assignment_submissions
CREATE TRIGGER submission_score_history_trigger
    AFTER UPDATE ON assessment.assignment_submissions
    FOR EACH ROW EXECUTE FUNCTION history.log_submission_score_changes();

-- ============================================
-- ПРЕДСТАВЛЕНИЯ (VIEWS) ДЛЯ ОТЧЕТОВ
-- ============================================

-- Представление 1: Отчет по успеваемости студентов по курсам
CREATE OR REPLACE VIEW reports.student_performance_report AS
SELECT 
    u.user_id,
    u.username,
    u.first_name,
    u.last_name,
    c.course_id,
    c.title AS course_title,
    ce.enrollment_id,
    ce.enrolled_at,
    ce.status AS enrollment_status,
    ce.final_grade,
    ce.completion_date,
    COUNT(DISTINCT lp.lesson_id) AS lessons_completed,
    COUNT(DISTINCT l.lesson_id) AS total_lessons,
    ROUND(
        CASE 
            WHEN COUNT(DISTINCT l.lesson_id) > 0 
            THEN (COUNT(DISTINCT lp.lesson_id)::DECIMAL / COUNT(DISTINCT l.lesson_id)) * 100 
            ELSE 0 
        END, 2
    ) AS completion_percentage
FROM core.users u
JOIN learning.course_enrollments ce ON u.user_id = ce.student_id
JOIN core.courses c ON ce.course_id = c.course_id
LEFT JOIN core.modules m ON c.course_id = m.course_id
LEFT JOIN core.lessons l ON m.module_id = l.module_id
LEFT JOIN learning.lesson_progress lp ON ce.enrollment_id = lp.enrollment_id 
    AND l.lesson_id = lp.lesson_id 
    AND lp.status = 'completed'
WHERE u.role = 'student'
GROUP BY u.user_id, u.username, u.first_name, u.last_name, 
         c.course_id, c.title, ce.enrollment_id, ce.enrolled_at, 
         ce.status, ce.final_grade, ce.completion_date;

-- Представление 2: Отчет по активности преподавателей
CREATE OR REPLACE VIEW reports.instructor_activity_report AS
SELECT 
    u.user_id AS instructor_id,
    u.username,
    u.first_name,
    u.last_name,
    COUNT(DISTINCT c.course_id) AS total_courses,
    COUNT(DISTINCT CASE WHEN c.is_published THEN c.course_id END) AS published_courses,
    COUNT(DISTINCT ce.enrollment_id) AS total_enrollments,
    COUNT(DISTINCT ce.student_id) AS unique_students,
    COUNT(DISTINCT a.assignment_id) AS total_assignments,
    COUNT(DISTINCT asub.submission_id) AS total_submissions,
    COUNT(DISTINCT CASE WHEN asub.status = 'graded' THEN asub.submission_id END) AS graded_submissions,
    AVG(asub.score) AS avg_submission_score,
    AVG(ce.final_grade) AS avg_course_grade
FROM core.users u
LEFT JOIN core.courses c ON u.user_id = c.instructor_id
LEFT JOIN learning.course_enrollments ce ON c.course_id = ce.course_id
LEFT JOIN core.modules m ON c.course_id = m.course_id
LEFT JOIN core.lessons l ON m.module_id = l.module_id
LEFT JOIN assessment.assignments a ON l.lesson_id = a.lesson_id
LEFT JOIN assessment.assignment_submissions asub ON a.assignment_id = asub.assignment_id
WHERE u.role = 'instructor'
GROUP BY u.user_id, u.username, u.first_name, u.last_name;

-- ============================================
-- ХРАНИМЫЕ ПРОЦЕДУРЫ
-- ============================================

-- Процедура 1: Автоматическое зачисление студента на курс с проверкой предпосылок
CREATE OR REPLACE PROCEDURE learning.enroll_student_in_course(
    p_student_id INT,
    p_course_id INT,
    OUT p_result_message TEXT
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_prerequisite_count INT;
    v_completed_prerequisites INT;
    v_existing_enrollment INT;
BEGIN
    -- Проверка существующего зачисления
    SELECT enrollment_id INTO v_existing_enrollment
    FROM learning.course_enrollments
    WHERE student_id = p_student_id AND course_id = p_course_id;
    
    IF v_existing_enrollment IS NOT NULL THEN
        p_result_message := 'Студент уже зачислен на этот курс';
        RETURN;
    END IF;
    
    -- Проверка предпосылок
    SELECT COUNT(*) INTO v_prerequisite_count
    FROM core.course_prerequisites
    WHERE course_id = p_course_id;
    
    IF v_prerequisite_count > 0 THEN
        SELECT COUNT(*) INTO v_completed_prerequisites
        FROM core.course_prerequisites cp
        JOIN learning.course_enrollments ce ON cp.required_course_id = ce.course_id
        WHERE cp.course_id = p_course_id
          AND ce.student_id = p_student_id
          AND ce.status = 'completed';
        
        IF v_completed_prerequisites < v_prerequisite_count THEN
            p_result_message := 'Не выполнены все предпосылки для курса';
            RETURN;
        END IF;
    END IF;
    
    -- Зачисление студента
    INSERT INTO learning.course_enrollments (student_id, course_id, status)
    VALUES (p_student_id, p_course_id, 'active');
    
    p_result_message := 'Студент успешно зачислен на курс';
END;
$$;

-- Процедура 2: Выдача сертификата при завершении курса
CREATE OR REPLACE PROCEDURE learning.issue_certificate_on_completion(
    p_enrollment_id INT,
    OUT p_certificate_number TEXT,
    OUT p_result_message TEXT
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_enrollment_status enrollment_status;
    v_final_grade DECIMAL(5,2);
    v_course_id INT;
    v_student_id INT;
    v_certificate_exists INT;
    v_lessons_total INT;
    v_lessons_completed INT;
    v_completion_percentage DECIMAL(5,2);
BEGIN
    -- Получение данных о зачислении
    SELECT status, final_grade, course_id, student_id
    INTO v_enrollment_status, v_final_grade, v_course_id, v_student_id
    FROM learning.course_enrollments
    WHERE enrollment_id = p_enrollment_id;
    
    IF v_enrollment_status IS NULL THEN
        p_result_message := 'Зачисление не найдено';
        RETURN;
    END IF;
    
    -- Проверка существующего сертификата
    SELECT certificate_id INTO v_certificate_exists
    FROM learning.certificates
    WHERE enrollment_id = p_enrollment_id;
    
    IF v_certificate_exists IS NOT NULL THEN
        SELECT certificate_number INTO p_certificate_number
        FROM learning.certificates
        WHERE enrollment_id = p_enrollment_id;
        p_result_message := 'Сертификат уже выдан';
        RETURN;
    END IF;
    
    -- Проверка завершения всех обязательных уроков
    SELECT COUNT(*) INTO v_lessons_total
    FROM core.lessons l
    JOIN core.modules m ON l.module_id = m.module_id
    WHERE m.course_id = v_course_id AND l.is_mandatory = true;
    
    SELECT COUNT(*) INTO v_lessons_completed
    FROM learning.lesson_progress lp
    JOIN core.lessons l ON lp.lesson_id = l.lesson_id
    JOIN core.modules m ON l.module_id = m.module_id
    WHERE lp.enrollment_id = p_enrollment_id
      AND m.course_id = v_course_id
      AND l.is_mandatory = true
      AND lp.status = 'completed';
    
    v_completion_percentage := CASE 
        WHEN v_lessons_total > 0 
        THEN (v_lessons_completed::DECIMAL / v_lessons_total) * 100 
        ELSE 0 
    END;
    
    -- Проверка условий выдачи сертификата
    IF v_enrollment_status != 'completed' OR v_final_grade IS NULL OR v_final_grade < 60 THEN
        p_result_message := 'Курс не завершен или оценка недостаточна для сертификата';
        RETURN;
    END IF;
    
    IF v_completion_percentage < 100 THEN
        p_result_message := 'Не все обязательные уроки завершены';
        RETURN;
    END IF;
    
    -- Генерация номера сертификата
    p_certificate_number := 'CERT-' || UPPER(SUBSTRING(MD5(RANDOM()::TEXT || NOW()::TEXT) FROM 1 FOR 16));
    
    -- Выдача сертификата
    INSERT INTO learning.certificates (enrollment_id, certificate_number, certificate_url)
    VALUES (
        p_enrollment_id, 
        p_certificate_number,
        'https://platform.example.com/certificates/' || p_certificate_number
    );
    
    p_result_message := 'Сертификат успешно выдан';
END;
$$;

-- ============================================
-- ХРАНИМЫЕ ФУНКЦИИ
-- ============================================

-- Функция 1: Расчет финальной оценки студента по курсу
CREATE OR REPLACE FUNCTION learning.calculate_course_grade(
    p_enrollment_id INT
)
RETURNS DECIMAL(5,2)
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    v_weighted_score DECIMAL(10,2) := 0;
    v_total_weight DECIMAL(10,2) := 0;
    v_assignment_score DECIMAL(5,2);
    v_assignment_weight DECIMAL(5,2);
    v_final_grade DECIMAL(5,2);
BEGIN
    -- Расчет на основе оценок за задания
    FOR v_assignment_score, v_assignment_weight IN
        SELECT 
            COALESCE(AVG(asub.score), 0),
            a.max_score
        FROM assessment.assignments a
        LEFT JOIN assessment.assignment_submissions asub 
            ON a.assignment_id = asub.assignment_id
            AND asub.student_id = (
                SELECT student_id 
                FROM learning.course_enrollments 
                WHERE enrollment_id = p_enrollment_id
            )
            AND asub.status = 'graded'
        WHERE a.lesson_id IN (
            SELECT l.lesson_id
            FROM core.lessons l
            JOIN core.modules m ON l.module_id = m.module_id
            JOIN learning.course_enrollments ce ON m.course_id = ce.course_id
            WHERE ce.enrollment_id = p_enrollment_id
        )
        GROUP BY a.assignment_id, a.max_score
    LOOP
        IF v_assignment_weight > 0 THEN
            v_weighted_score := v_weighted_score + (v_assignment_score * v_assignment_weight);
            v_total_weight := v_total_weight + v_assignment_weight;
        END IF;
    END LOOP;
    
    -- Расчет финальной оценки
    IF v_total_weight > 0 THEN
        v_final_grade := (v_weighted_score / v_total_weight);
    ELSE
        v_final_grade := 0;
    END IF;
    
    -- Ограничение оценки от 0 до 100
    IF v_final_grade > 100 THEN
        v_final_grade := 100;
    ELSIF v_final_grade < 0 THEN
        v_final_grade := 0;
    END IF;
    
    RETURN ROUND(v_final_grade, 2);
END;
$$;

-- Функция 2: Динамическое формирование отчета (с использованием динамического SQL)
CREATE OR REPLACE FUNCTION reports.generate_dynamic_report(
    p_report_type TEXT,
    p_start_date TIMESTAMPTZ DEFAULT NULL,
    p_end_date TIMESTAMPTZ DEFAULT NULL,
    p_user_id INT DEFAULT NULL,
    p_course_id INT DEFAULT NULL
)
RETURNS TABLE (
    report_data JSONB
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_sql TEXT;
    v_result JSONB;
BEGIN
    -- Формирование динамического SQL запроса в зависимости от типа отчета
    CASE p_report_type
        WHEN 'enrollments' THEN
            v_sql := format('
                SELECT jsonb_agg(
                    jsonb_build_object(
                        ''enrollment_id'', ce.enrollment_id,
                        ''student_name'', u.username,
                        ''course_title'', c.title,
                        ''enrolled_at'', ce.enrolled_at,
                        ''status'', ce.status,
                        ''final_grade'', ce.final_grade
                    )
                ) as report_data
                FROM learning.course_enrollments ce
                JOIN core.users u ON ce.student_id = u.user_id
                JOIN core.courses c ON ce.course_id = c.course_id
                WHERE 1=1
                %s %s %s
            ',
                CASE WHEN p_start_date IS NOT NULL 
                    THEN format(' AND ce.enrolled_at >= %L', p_start_date) 
                    ELSE '' END,
                CASE WHEN p_end_date IS NOT NULL 
                    THEN format(' AND ce.enrolled_at <= %L', p_end_date) 
                    ELSE '' END,
                CASE WHEN p_user_id IS NOT NULL 
                    THEN format(' AND ce.student_id = %s', p_user_id) 
                    ELSE '' END
            );
        
        WHEN 'submissions' THEN
            v_sql := format('
                SELECT jsonb_agg(
                    jsonb_build_object(
                        ''submission_id'', asub.submission_id,
                        ''student_name'', u.username,
                        ''assignment_title'', a.title,
                        ''course_title'', c.title,
                        ''submitted_at'', asub.submitted_at,
                        ''status'', asub.status,
                        ''score'', asub.score
                    )
                ) as report_data
                FROM assessment.assignment_submissions asub
                JOIN core.users u ON asub.student_id = u.user_id
                JOIN assessment.assignments a ON asub.assignment_id = a.assignment_id
                JOIN core.lessons l ON a.lesson_id = l.lesson_id
                JOIN core.modules m ON l.module_id = m.module_id
                JOIN core.courses c ON m.course_id = c.course_id
                WHERE 1=1
                %s %s %s %s
            ',
                CASE WHEN p_start_date IS NOT NULL 
                    THEN format(' AND asub.submitted_at >= %L', p_start_date) 
                    ELSE '' END,
                CASE WHEN p_end_date IS NOT NULL 
                    THEN format(' AND asub.submitted_at <= %L', p_end_date) 
                    ELSE '' END,
                CASE WHEN p_user_id IS NOT NULL 
                    THEN format(' AND asub.student_id = %s', p_user_id) 
                    ELSE '' END,
                CASE WHEN p_course_id IS NOT NULL 
                    THEN format(' AND c.course_id = %s', p_course_id) 
                    ELSE '' END
            );
        
        WHEN 'courses' THEN
            v_sql := format('
                SELECT jsonb_agg(
                    jsonb_build_object(
                        ''course_id'', c.course_id,
                        ''title'', c.title,
                        ''instructor_name'', u.username,
                        ''is_published'', c.is_published,
                        ''created_at'', c.created_at,
                        ''enrollments_count'', (
                            SELECT COUNT(*) 
                            FROM learning.course_enrollments ce 
                            WHERE ce.course_id = c.course_id
                        )
                    )
                ) as report_data
                FROM core.courses c
                LEFT JOIN core.users u ON c.instructor_id = u.user_id
                WHERE 1=1
                %s %s %s
            ',
                CASE WHEN p_start_date IS NOT NULL 
                    THEN format(' AND c.created_at >= %L', p_start_date) 
                    ELSE '' END,
                CASE WHEN p_end_date IS NOT NULL 
                    THEN format(' AND c.created_at <= %L', p_end_date) 
                    ELSE '' END,
                CASE WHEN p_course_id IS NOT NULL 
                    THEN format(' AND c.course_id = %s', p_course_id) 
                    ELSE '' END
            );
        
        ELSE
            RAISE EXCEPTION 'Неизвестный тип отчета: %', p_report_type;
    END CASE;
    
    -- Выполнение динамического SQL
    EXECUTE v_sql INTO v_result;
    
    -- Возврат результата
    RETURN QUERY SELECT COALESCE(v_result, '[]'::jsonb);
END;
$$;

-- ============================================
-- РОЛИ И ПРАВА ДОСТУПА
-- ============================================

-- Создание ролей
CREATE ROLE db_admin;
CREATE ROLE db_operator;
CREATE ROLE db_client;

-- Администратор: полный доступ ко всем схемам
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA core TO db_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA learning TO db_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA assessment TO db_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA history TO db_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA reports TO db_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA core TO db_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA learning TO db_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA assessment TO db_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA history TO db_admin;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA learning TO db_admin;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA reports TO db_admin;
GRANT ALL PRIVILEGES ON ALL PROCEDURES IN SCHEMA learning TO db_admin;
GRANT USAGE ON SCHEMA core TO db_admin;
GRANT USAGE ON SCHEMA learning TO db_admin;
GRANT USAGE ON SCHEMA assessment TO db_admin;
GRANT USAGE ON SCHEMA history TO db_admin;
GRANT USAGE ON SCHEMA reports TO db_admin;

-- Оператор: доступ на чтение и запись к определенным данным
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA core TO db_operator;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA learning TO db_operator;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA assessment TO db_operator;
GRANT SELECT ON ALL TABLES IN SCHEMA history TO db_operator;
GRANT SELECT ON ALL TABLES IN SCHEMA reports TO db_operator;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA core TO db_operator;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA learning TO db_operator;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA assessment TO db_operator;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA learning TO db_operator;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA reports TO db_operator;
GRANT EXECUTE ON ALL PROCEDURES IN SCHEMA learning TO db_operator;
GRANT USAGE ON SCHEMA core TO db_operator;
GRANT USAGE ON SCHEMA learning TO db_operator;
GRANT USAGE ON SCHEMA assessment TO db_operator;
GRANT USAGE ON SCHEMA history TO db_operator;
GRANT USAGE ON SCHEMA reports TO db_operator;

-- Ограничение оператора: не может удалять данные
REVOKE DELETE ON ALL TABLES IN SCHEMA core FROM db_operator;
REVOKE DELETE ON ALL TABLES IN SCHEMA learning FROM db_operator;
REVOKE DELETE ON ALL TABLES IN SCHEMA assessment FROM db_operator;

-- Клиент: доступ только на чтение
GRANT SELECT ON ALL TABLES IN SCHEMA core TO db_client;
GRANT SELECT ON ALL TABLES IN SCHEMA learning TO db_client;
GRANT SELECT ON ALL TABLES IN SCHEMA assessment TO db_client;
GRANT SELECT ON ALL TABLES IN SCHEMA reports TO db_client;
GRANT USAGE ON SCHEMA core TO db_client;
GRANT USAGE ON SCHEMA learning TO db_client;
GRANT USAGE ON SCHEMA assessment TO db_client;
GRANT USAGE ON SCHEMA reports TO db_client;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA learning TO db_client;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA reports TO db_client;

-- Применение прав к будущим объектам
ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT ALL ON TABLES TO db_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA learning GRANT ALL ON TABLES TO db_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA assessment GRANT ALL ON TABLES TO db_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA history GRANT ALL ON TABLES TO db_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA reports GRANT ALL ON TABLES TO db_admin;

ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT SELECT, INSERT, UPDATE ON TABLES TO db_operator;
ALTER DEFAULT PRIVILEGES IN SCHEMA learning GRANT SELECT, INSERT, UPDATE ON TABLES TO db_operator;
ALTER DEFAULT PRIVILEGES IN SCHEMA assessment GRANT SELECT, INSERT, UPDATE ON TABLES TO db_operator;

ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT SELECT ON TABLES TO db_client;
ALTER DEFAULT PRIVILEGES IN SCHEMA learning GRANT SELECT ON TABLES TO db_client;
ALTER DEFAULT PRIVILEGES IN SCHEMA assessment GRANT SELECT ON TABLES TO db_client;
ALTER DEFAULT PRIVILEGES IN SCHEMA reports GRANT SELECT ON TABLES TO db_client;