-- создание функции триггера
CREATE OR REPLACE FUNCTION calculate_trip_cost()
RETURNS TRIGGER AS $$
BEGIN
    -- Расчет общей суммы: (дни * суточные) + стоимость билетов
    NEW.total_cost := (NEW.days * NEW.per_diem) + 2*NEW.ticket_price;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- создание триггера
CREATE TRIGGER trip_cost_trigger
    BEFORE INSERT OR UPDATE OF days, per_diem, ticket_price ON trips
    FOR EACH ROW
    EXECUTE FUNCTION calculate_trip_cost();

-- Создаем хранимую процедуру для безопасного создания пользователей
CREATE OR REPLACE FUNCTION create_user_with_role(
    p_username VARCHAR(255),
    p_password VARCHAR(255),
    p_role_name VARCHAR(50)
) RETURNS VOID AS $$
DECLARE
    v_user_id INTEGER;
    v_role_id INTEGER;
    v_existing_user INTEGER;
BEGIN
    -- Проверяем, существует ли пользователь с таким именем
    SELECT user_id INTO v_existing_user FROM users WHERE user_name = p_username;
    
    IF v_existing_user IS NOT NULL THEN
        RAISE EXCEPTION 'Пользователь с именем "%" уже существует', p_username;
    END IF;
    
    -- Вставляем пользователя
    INSERT INTO users (user_name, user_passwd) 
    VALUES (p_username, p_password)
    RETURNING user_id INTO v_user_id;
    
    -- Получаем ID роли
    SELECT role_id INTO v_role_id FROM roles WHERE role_name = p_role_name;
    
    IF v_role_id IS NULL THEN
        -- Если роль не найдена, откатываем транзакцию
        RAISE EXCEPTION 'Роль "%" не найдена', p_role_name;
    END IF;
    
    -- Связываем пользователя с ролью
    INSERT INTO user_roles (user_id, role_id) VALUES (v_user_id, v_role_id);
    
END;
$$ LANGUAGE plpgsql;