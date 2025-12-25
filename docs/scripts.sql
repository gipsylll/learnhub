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
    reviewed_at TIMESTAMPTZ


    CONSTRAINT s3_location_check CHECK (
        (s3_bucket IS NULL AND s3_object_key IS NULL) OR
        (s3_bucket IS NOT NULL AND s3_object_key IS NOT NULL)
);

-- Сертификаты
CREATE TABLE certificates (
    certificate_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL UNIQUE REFERENCES course_enrollments(enrollment_id) ON DELETE CASCADE,
    certificate_number VARCHAR(50) NOT NULL UNIQUE,
    issued_at TIMESTAMPTZ DEFAULT NOW(),
    certificate_url VARCHAR(500)
);