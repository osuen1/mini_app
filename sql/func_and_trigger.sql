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