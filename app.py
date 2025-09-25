import streamlit as st
import psycopg2
import pandas as pd
from datetime import datetime

# Настройки страницы
st.set_page_config(
    page_title="Учет командировочных расходов",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Подключение к БД
@st.cache_resource
def init_connection():
    return psycopg2.connect(
        host="localhost",
        database="pz4",
        user="postgres",
        password="12345678"
    )

conn = init_connection()

# Стили CSS для современного вида
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 2rem;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .stButton button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
    }
    .stButton button:hover {
        background-color: #45a049;
    }
    .dataframe {
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Функции для работы с БД
def execute_query(query, params=None):
    with conn.cursor() as cur:
        cur.execute(query, params)
        conn.commit()
        return cur

def fetch_data(query, params=None):
    with conn.cursor() as cur:
        cur.execute(query, params)
        return cur.fetchall()

def get_employees():
    return fetch_data("SELECT employee_id, full_name FROM employees ORDER BY full_name")

def get_organizations():
    return fetch_data("SELECT organization_id, name FROM organizations ORDER BY name")

# Главный заголовок
st.markdown('<h1 class="main-header">✈️ Учет командировочных расходов</h1>', unsafe_allow_html=True)

# Боковая панель навигации
st.sidebar.title("Навигация")
page = st.sidebar.radio("Выберите раздел:", [
    "📊 Обзор данных",
    "👥 Сотрудники",
    "🏢 Организации",
    "✈️ Командировки",
    "📈 Аналитика"
])

# Страница: Обзор данных
if page == "📊 Обзор данных":
    st.markdown('<h2 class="section-header">📊 Общий обзор данных</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_employees = fetch_data("SELECT COUNT(*) FROM employees")[0][0]
        st.metric("Всего сотрудников", total_employees)
    
    with col2:
        total_organizations = fetch_data("SELECT COUNT(*) FROM organizations")[0][0]
        st.metric("Всего организаций", total_organizations)
    
    with col3:
        total_trips = fetch_data("SELECT COUNT(*) FROM trips")[0][0]
        st.metric("Всего командировок", total_trips)
    
    st.subheader("Последние командировки")
    recent_trips = fetch_data("""
        SELECT t.departure_date, e.full_name, o.name, t.total_cost 
        FROM trips t
        JOIN employees e ON t.employee_id = e.employee_id
        JOIN organizations o ON t.organization_id = o.organization_id
        ORDER BY t.departure_date DESC LIMIT 5
    """)
    
    if recent_trips:
        df_trips = pd.DataFrame(recent_trips, columns=["Дата", "Сотрудник", "Организация", "Стоимость"])
        st.dataframe(df_trips, use_container_width=True)
    else:
        st.info("Нет данных о командировках")

# Страница: Сотрудники
elif page == "👥 Сотрудники":
    st.markdown('<h2 class="section-header">👥 Управление сотрудниками</h2>', unsafe_allow_html=True)
    
    # Добавление нового сотрудника
    with st.expander("➕ Добавить нового сотрудника"):
        with st.form("add_employee"):
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("ФИО")
                position = st.text_input("Должность")
            with col2:
                department = st.text_input("Отдел")
                phone = st.text_input("Телефон")
            
            if st.form_submit_button("Добавить сотрудника"):
                if full_name and position and department:
                    execute_query(
                        "INSERT INTO employees (full_name, department, position, phone) VALUES (%s, %s, %s, %s)",
                        (full_name, department, position, phone)
                    )
                    st.success("Сотрудник добавлен!")
                    st.rerun()
                else:
                    st.error("Заполните обязательные поля")
    
    # Просмотр и удаление сотрудников
    st.subheader("Список сотрудников")
    employees = fetch_data("SELECT * FROM employees ORDER BY full_name")
    
    if employees:
        df_employees = pd.DataFrame(employees, columns=["ID", "ФИО", "Отдел", "Должность", "Телефон"])
        
        # Поиск
        search_term = st.text_input("Поиск сотрудника")
        if search_term:
            df_employees = df_employees[df_employees['ФИО'].str.contains(search_term, case=False)]
        
        st.dataframe(df_employees, use_container_width=True, hide_index=True)
        
        # Удаление сотрудника
        with st.expander("🗑️ Удалить сотрудника"):
            employee_to_delete = st.selectbox(
                "Выберите сотрудника для удаления",
                options=[f"{emp[0]} - {emp[1]}" for emp in employees],
                key="delete_emp"
            )
            if st.button("Удалить выбранного сотрудника", type="primary"):
                emp_id = employee_to_delete.split(" - ")[0]
                execute_query("DELETE FROM employees WHERE employee_id = %s", (emp_id,))
                st.success("Сотрудник удален!")
                st.rerun()
    else:
        st.info("Нет данных о сотрудниках")

# Страница: Организации
elif page == "🏢 Организации":
    st.markdown('<h2 class="section-header">🏢 Управление организациями</h2>', unsafe_allow_html=True)
    
    # Добавление новой организации
    with st.expander("➕ Добавить новую организацию"):
        with st.form("add_organization"):
            name = st.text_input("Название организации")
            address = st.text_area("Адрес")
            phone = st.text_input("Телефон")
            
            if st.form_submit_button("Добавить организацию"):
                if name:
                    execute_query(
                        "INSERT INTO organizations (name, address, phone) VALUES (%s, %s, %s)",
                        (name, address, phone)
                    )
                    st.success("Организация добавлена!")
                    st.rerun()
                else:
                    st.error("Название организации обязательно")
    
    # Просмотр и удаление организаций
    st.subheader("Список организаций")
    organizations = fetch_data("SELECT * FROM organizations ORDER BY name")
    
    if organizations:
        df_orgs = pd.DataFrame(organizations, columns=["ID", "Название", "Адрес", "Телефон"])
        st.dataframe(df_orgs, use_container_width=True, hide_index=True)
        
        # Удаление организации
        with st.expander("🗑️ Удалить организацию"):
            org_to_delete = st.selectbox(
                "Выберите организацию для удаления",
                options=[f"{org[0]} - {org[1]}" for org in organizations],
                key="delete_org"
            )
            if st.button("Удалить выбранную организацию", type="primary"):
                org_id = org_to_delete.split(" - ")[0]
                execute_query("DELETE FROM organizations WHERE organization_id = %s", (org_id,))
                st.success("Организация удалена!")
                st.rerun()
    else:
        st.info("Нет данных об организациях")

# Страница: Командировки
elif page == "✈️ Командировки":
    st.markdown('<h2 class="section-header">✈️ Управление командировками</h2>', unsafe_allow_html=True)
    
    # Добавление новой командировки
    with st.expander("➕ Добавить новую командировку"):
        with st.form("add_trip"):
            col1, col2 = st.columns(2)
            
            with col1:
                departure_date = st.date_input("Дата выезда", datetime.now())
                days = st.number_input("Количество дней", min_value=1, value=1)
                per_diem = st.number_input("Суточные расходы", min_value=0.0, value=0.0)
            
            with col2:
                employees = get_employees()
                organizations = get_organizations()
                
                employee_id = st.selectbox(
                    "Сотрудник",
                    options=[f"{emp[0]} - {emp[1]}" for emp in employees]
                )
                
                organization_id = st.selectbox(
                    "Организация",
                    options=[f"{org[0]} - {org[1]}" for org in organizations]
                )
                
                ticket_price = st.number_input("Стоимость билетов", min_value=0.0, value=0.0)
            
            if st.form_submit_button("Добавить командировку"):
                emp_id = employee_id.split(" - ")[0]
                org_id = organization_id.split(" - ")[0]
                
                execute_query(
                    """INSERT INTO trips (departure_date, employee_id, organization_id, days, per_diem, ticket_price)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                    (departure_date, emp_id, org_id, days, per_diem, ticket_price)
                )
                st.success("Командировка добавлена!")
                st.rerun()
    
    # Просмотр командировок
    st.subheader("Список командировок")
    trips = fetch_data("""
        SELECT t.trip_id, t.departure_date, e.full_name, o.name, t.days, t.per_diem, t.ticket_price, t.total_cost
        FROM trips t
        JOIN employees e ON t.employee_id = e.employee_id
        JOIN organizations o ON t.organization_id = o.organization_id
        ORDER BY t.departure_date DESC
    """)
    
    if trips:
        df_trips = pd.DataFrame(trips, columns=["ID", "Дата", "Сотрудник", "Организация", "Дни", "Суточные", "Билеты", "Общая сумма"])
        st.dataframe(df_trips, use_container_width=True, hide_index=True)
        
        # Удаление командировки
        with st.expander("🗑️ Удалить командировку"):
            trip_to_delete = st.selectbox(
                "Выберите командировку для удаления",
                options=[f"{trip[0]} - {trip[2]} -> {trip[3]}" for trip in trips],
                key="delete_trip"
            )
            if st.button("Удалить выбранную командировку", type="primary"):
                trip_id = trip_to_delete.split(" - ")[0]
                execute_query("DELETE FROM trips WHERE trip_id = %s", (trip_id,))
                st.success("Командировка удалена!")
                st.rerun()
    else:
        st.info("Нет данных о командировках")

# Страница: Аналитика
elif page == "📈 Аналитика":
    st.markdown('<h2 class="section-header">📈 Аналитика командировок</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Общие расходы по отделам")
        dept_stats = fetch_data("""
            SELECT e.department, SUM(t.total_cost) as total
            FROM trips t
            JOIN employees e ON t.employee_id = e.employee_id
            GROUP BY e.department
            ORDER BY total DESC
        """)
        
        if dept_stats:
            df_dept = pd.DataFrame(dept_stats, columns=["Отдел", "Общие расходы"])
            st.bar_chart(df_dept.set_index("Отдел"))
    
    with col2:
        st.subheader("Количество командировок по месяцам")
        monthly_stats = fetch_data("""
            SELECT DATE_TRUNC('month', departure_date) as month, COUNT(*) as count
            FROM trips
            GROUP BY month
            ORDER BY month
        """)
        
        if monthly_stats:
            df_monthly = pd.DataFrame(monthly_stats, columns=["Месяц", "Количество"])
            df_monthly["Месяц"] = pd.to_datetime(df_monthly["Месяц"])
            st.line_chart(df_monthly.set_index("Месяц"))
    
    st.subheader("Топ-5 самых дорогих командировок")
    expensive_trips = fetch_data("""
        SELECT e.full_name, o.name, t.total_cost
        FROM trips t
        JOIN employees e ON t.employee_id = e.employee_id
        JOIN organizations o ON t.organization_id = o.organization_id
        ORDER BY t.total_cost DESC LIMIT 5
    """)
    
    if expensive_trips:
        df_expensive = pd.DataFrame(expensive_trips, columns=["Сотрудник", "Организация", "Стоимость"])
        st.dataframe(df_expensive, use_container_width=True)

# Запуск приложения
if __name__ == "__main__":
    st.sidebar.info('''''')