INSERT INTO employees (full_name, department, position, phone) VALUES
('Иванов Александр Петрович', 'Отдел продаж', 'Менеджер', '123-45-67'),
('Петрова Елена Владимировна', 'Бухгалтерия', 'Главный бухгалтер', '234-56-78'),
('Сидоров Михаил Иванович', 'ИТ-отдел', 'Программист', '345-67-89'),
('Козлова Ольга Сергеевна', 'Маркетинг', 'Маркетолог', '456-78-90'),
('Николаев Дмитрий Алексеевич', 'Логистика', 'Логист', '567-89-01');

INSERT INTO organizations (name, address, phone) VALUES
('ООО "Газпром"', 'Москва, ул. Наметкина, 16', '+7-495-719-30-01'),
('ПАО "Сбербанк"', 'Москва, ул. Вавилова, 19', '+7-495-957-57-31'),
('Яндекс LLC', 'Москва, ул. Льва Толстого, 16', '+7-495-739-70-00'),
('ООО "МТС"', 'Москва, ул. Марксистская, 4', '+7-495-766-01-66'),
('ПАО "Ростелеком"', 'Москва, ул. Тверская, 7', '+7-800-100-08-00');

INSERT INTO trips (departure_date, employee_id, organization_id, days, per_diem, ticket_price) VALUES
('2024-01-15', 1, 1, 5, 2500.00, 15000.00),
('2024-02-20', 2, 2, 3, 3000.00, 8000.00),
('2024-03-10', 3, 3, 7, 2000.00, 12000.00),
('2024-04-05', 4, 4, 2, 3500.00, 5000.00),
('2024-05-12', 5, 5, 4, 2800.00, 10000.00);

INSERT INTO roles (role_name) VALUES 
('admin'),
('manager'),
('viewer')
ON CONFLICT (role_name) DO NOTHING;

-- 2. Затем создаем пользователей и сразу получаем их ID
INSERT INTO users (user_name, user_passwd) VALUES 
('admin', '$2b$12$R/nfFz1HiUxGv60g/CTP2OiLhLwmL69HiMdHmRhFQe.H299m1q/G.'),
('manager1', '$2b$12$OzXaJowrZTQC3.Ngcp77Se5GxS7EzaTX5P0Pk67jtY26/y4Aetk5S'),
('viewer1', '$2b$12$fvculdxHdYdsAGab1TifFeBm3n0iCW1uqlMTxup0vZ3QAyWG2Weiy')
ON CONFLICT (user_name) DO NOTHING;

-- 3. Теперь связываем пользователей с ролями, используя явные ID
INSERT INTO user_roles (user_id, role_id) VALUES 
(
    (SELECT user_id FROM users WHERE user_name = 'admin'),
    (SELECT role_id FROM roles WHERE role_name = 'admin')
),
(
    (SELECT user_id FROM users WHERE user_name = 'manager1'),
    (SELECT role_id FROM roles WHERE role_name = 'manager')
),
(
    (SELECT user_id FROM users WHERE user_name = 'viewer1'),
    (SELECT role_id FROM roles WHERE role_name = 'viewer')
)
ON CONFLICT DO NOTHING;




-- Обновляем таблицы для хранения зашифрованных данных
ALTER TABLE employees 
ADD COLUMN full_name_encrypted VARCHAR(500),
ADD COLUMN department_encrypted VARCHAR(500),
ADD COLUMN position_encrypted VARCHAR(500),
ADD COLUMN phone_encrypted VARCHAR(500);

ALTER TABLE organizations 
ADD COLUMN name_encrypted VARCHAR(500),
ADD COLUMN address_encrypted VARCHAR(500),
ADD COLUMN phone_encrypted VARCHAR(500);

ALTER TABLE trips 
ADD COLUMN departure_date_encrypted VARCHAR(500),
ADD COLUMN days_encrypted VARCHAR(500),
ADD COLUMN per_diem_encrypted VARCHAR(500),
ADD COLUMN ticket_price_encrypted VARCHAR(500),
ADD COLUMN total_cost_encrypted VARCHAR(500);

-- Создаем представления для удобной работы с расшифрованными данными
CREATE OR REPLACE VIEW employees_decrypted AS
SELECT 
    employee_id,
    full_name_encrypted as full_name,
    department_encrypted as department,
    position_encrypted as position,
    phone_encrypted as phone
FROM employees;

CREATE OR REPLACE VIEW organizations_decrypted AS
SELECT 
    organization_id,
    name_encrypted as name,
    address_encrypted as address,
    phone_encrypted as phone
FROM organizations;

CREATE OR REPLACE VIEW trips_decrypted AS
SELECT 
    trip_id,
    departure_date_encrypted as departure_date,
    employee_id,
    organization_id,
    days_encrypted as days,
    per_diem_encrypted as per_diem,
    ticket_price_encrypted as ticket_price,
    total_cost_encrypted as total_cost
FROM trips;