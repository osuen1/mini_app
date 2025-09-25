CREATE TABLE IF NOT EXISTS employees(
    employee_id SERIAL PRIMARY KEY,  -- Уникальный ID сотрудника (счетчик)
    full_name VARCHAR(255) NOT NULL, -- Ф.И.О.
    department VARCHAR(255) NOT NULL, -- Отдел
    position VARCHAR(255) NOT NULL,   -- Должность
    phone VARCHAR(50)                 -- Телефон
);
CREATE TABLE IF NOT EXISTS organizations(
    organization_id SERIAL PRIMARY KEY, -- Уникальный ID организации (счетчик)
    name VARCHAR(255) NOT NULL UNIQUE, -- Наименование организации
    address TEXT,                      -- Адрес
    phone VARCHAR(50)                  -- Телефон
);

CREATE TABLE IF NOT EXISTS trips (
    trip_id SERIAL PRIMARY KEY,
    departure_date DATE NOT NULL,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    organization_id INTEGER NOT NULL REFERENCES organizations(organization_id) ON DELETE CASCADE,
    days INTEGER NOT NULL CHECK (days > 0),
    per_diem NUMERIC(10, 2) NOT NULL CHECK (per_diem >= 0),
    ticket_price NUMERIC(10, 2) NOT NULL CHECK (ticket_price >= 0),
    total_cost NUMERIC(10, 2) -- Поле будет заполняться триггером
);

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY UNIQUE,
    user_name VARCHAR(255) NOT NULL UNIQUE,
    user_passwd VARCHAR(255) NOT NULL
);

-- Таблица ролей
CREATE TABLE IF NOT EXISTS roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

-- Таблица для связи пользователей с ролями
CREATE TABLE IF NOT EXISTS user_roles (
    user_id INTEGER REFERENCES users(user_id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(role_id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

-- Вставляем базовые роли
INSERT INTO roles (role_name) VALUES 
('admin'),
('manager'),
('viewer')
ON CONFLICT (role_name) DO NOTHING;

-- Создаем тестовых пользователей (пароли захешированы bcrypt)
-- Пароль для всех: 'password123'
INSERT INTO users (user_name, user_passwd) VALUES 
('admin', '$2b$12$LQv3c1yqBWVH.1s5R6TkBeY6YzQ7b5W8ZJ8a9dC7e6f5g3h2i1j0k'),
('manager1', '$2b$12$LQv3c1yqBWVH.1s5R6TkBeY6YzQ7b5W8ZJ8a9dC7e6f5g3h2i1j0k'),
('viewer1', '$2b$12$LQv3c1yqBWVH.1s5R6TkBeY6YzQ7b5W8ZJ8a9dC7e6f5g3h2i1j0k')
ON CONFLICT (user_name) DO NOTHING;

-- Назначаем роли пользователям
INSERT INTO user_roles (user_id, role_id) VALUES 
(1, 1), -- admin имеет роль admin
(2, 2), -- manager1 имеет роль manager
(3, 3)  -- viewer1 имеет роль viewer
ON CONFLICT DO NOTHING;

-- Создаем представление для удобного получения прав пользователей
CREATE OR REPLACE VIEW user_permissions AS
SELECT 
    u.user_id,
    u.user_name,
    r.role_name,
    CASE 
        WHEN r.role_name = 'admin' THEN 'all'
        WHEN r.role_name = 'manager' THEN 'read_write'
        WHEN r.role_name = 'viewer' THEN 'read_only'
    END as permissions
FROM users u
JOIN user_roles ur ON u.user_id = ur.user_id
JOIN roles r ON ur.role_id = r.role_id;

CREATE OR REPLACE VIEW trip_details AS
SELECT 
    t.trip_id,
    t.departure_date AS "Дата выезда",
    e.full_name AS "ФИО сотрудника",
    e.position AS "Должность",
    e.department AS "Отдел",
    o.name AS "Организация",
    t.days AS "Количество дней",
    t.per_diem AS "Суточные расходы",
    t.ticket_price AS "Стоимость билетов",
    t.total_cost AS "Общая сумма расходов"
FROM trips t
JOIN employees e ON t.employee_id = e.employee_id
JOIN organizations o ON t.organization_id = o.organization_id
ORDER BY t.departure_date DESC;