import streamlit as st
import psycopg2
import pandas as pd
from datetime import datetime
import bcrypt
from encryption import encrypt_field, decrypt_field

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
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
        border: 1px solid #ddd;
        border-radius: 10px;
        background-color: #f9f9f9;
    }
    .user-info {
        background-color: #e8f5e8;
        padding: 0.5rem;
        border-radius: 5px;
        margin-bottom: 1rem;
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

def fetch_one(query, params=None):
    with conn.cursor() as cur:
        cur.execute(query, params)
        return cur.fetchone()

# Функции аутентификации
def verify_password(plain_password, hashed_password):
    """Проверка пароля"""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except:
        return False

def authenticate_user(username, password):
    """Аутентификация пользователя"""
    user_data = fetch_one(
        "SELECT user_id, user_name, user_passwd FROM users WHERE user_name = %s",
        (username,)
    )
    
    if user_data and verify_password(password, user_data[2]):
        # Получаем права пользователя
        permissions = fetch_one(
            "SELECT permissions FROM user_permissions WHERE user_name = %s",
            (username,)
        )
        return {
            'user_id': user_data[0],
            'user_name': user_data[1],
            'permissions': permissions[0] if permissions else 'read_only'
        }
    return None

def has_permission(required_permission):
    """Проверка прав доступа"""
    if 'user' not in st.session_state:
        return False
    
    user_permissions = st.session_state.user['permissions']
    
    if user_permissions == 'all':  # admin
        return True
    elif user_permissions == 'read_write' and required_permission in ['read', 'write']:  # manager
        return True
    elif user_permissions == 'read_only' and required_permission == 'read':  # viewer
        return True
    
    return False

# Страница входа
def login_page():
    st.markdown('<h2 style="text-align: center;">🔐 Вход в систему</h2>', unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("👤 Имя пользователя")
        password = st.text_input("🔒 Пароль", type="password")
        
        if st.form_submit_button("Войти", use_container_width=True):
            user = authenticate_user(username, password)
            if user:
                st.session_state.user = user
                st.session_state.authenticated = True
                st.success(f"Добро пожаловать, {user['user_name']}!")
                st.rerun()
            else:
                st.error("Неверное имя пользователя или пароль")
    
    # Тестовые данные для демонстрации
    with st.expander("Тестовые пользователи"):
        st.write("""
        **admin** - полный доступ (логин: admin, пароль: 12345678)
        **manager1** - чтение и запись (логин: manager1, пароль: 123456789)  
        **viewer1** - только просмотр (логин: viewer1, пароль: 1234567891)
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Функции для работы с данными
def save_employee(full_name, department, position, phone):
    """Сохраняет сотрудника с шифрованием данных"""
    query = """
        INSERT INTO employees (full_name, department, position, phone) 
        VALUES (%s, %s, %s, %s)
    """
    params = (
        encrypt_field(full_name),
        encrypt_field(department), 
        encrypt_field(position),
        encrypt_field(phone)
    )
    execute_query(query, params)

def get_employees():
    """Получает сотрудников с дешифровкой данных"""
    employees = fetch_data("SELECT * FROM employees ORDER BY employee_id")
    decrypted_employees = []
    for emp in employees:
        decrypted_employees.append({
            'id': emp[0],
            'full_name': decrypt_field(emp[1]),
            'department': decrypt_field(emp[2]),
            'position': decrypt_field(emp[3]),
            'phone': decrypt_field(emp[4])
        })
    return decrypted_employees

def save_organization(name, address, phone):
    """Сохраняет организацию с шифрованием данных"""
    query = """
        INSERT INTO organizations (name, address, phone) 
        VALUES (%s, %s, %s)
    """
    params = (
        encrypt_field(name),
        encrypt_field(address),
        encrypt_field(phone)
    )
    execute_query(query, params)

def get_organizations():
    """Получает организации с дешифровкой данных"""
    orgs = fetch_data("SELECT * FROM organizations ORDER BY organization_id")
    decrypted_orgs = []
    for org in orgs:
        decrypted_orgs.append({
            'id': org[0],
            'name': decrypt_field(org[1]),
            'address': decrypt_field(org[2]),
            'phone': decrypt_field(org[3])
        })
    return decrypted_orgs

def save_trip(departure_date, employee_id, organization_id, days, per_diem, ticket_price):
    """Сохраняет командировку с шифрованием данных"""
    total_cost = (days * per_diem) + ticket_price
    
    query = """
        INSERT INTO trips (departure_date, employee_id, organization_id, days, per_diem, ticket_price, total_cost) 
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        encrypt_field(str(departure_date)),
        employee_id,
        organization_id,
        days,
        per_diem,
        ticket_price,
        total_cost
    )
    execute_query(query, params)

def get_trips():
    """Получает командировки с дешифровкой данных"""
    query = """
        SELECT 
            t.trip_id,
            t.departure_date,
            t.employee_id,
            t.organization_id,
            t.days,
            t.per_diem,
            t.ticket_price,
            t.total_cost,
            e.full_name as employee_name,
            o.name as organization_name
        FROM trips t
        LEFT JOIN employees e ON t.employee_id = e.employee_id
        LEFT JOIN organizations o ON t.organization_id = o.organization_id
        ORDER BY t.trip_id DESC
    """
    trips_data = fetch_data(query)
    
    decrypted_trips = []
    for trip in trips_data:
        decrypted_trips.append({
            'id': trip[0],
            'departure_date': decrypt_field(trip[1]),
            'employee_id': trip[2],
            'organization_id': trip[3],
            'days': decrypt_field(trip[4]),
            'per_diem': decrypt_field(trip[5]),
            'ticket_price': decrypt_field(trip[6]),
            'total_cost': decrypt_field(trip[7]),
            'employee_name': decrypt_field(trip[8]) if trip[8] else "Неизвестный сотрудник",
            'organization_name': decrypt_field(trip[9]) if trip[9] else "Неизвестная организация"
        })
    return decrypted_trips

def get_employees_for_dropdown():
    """Получает сотрудников для выпадающего списка"""
    employees = get_employees()
    return [f"{emp['id']} - {emp['full_name']}" for emp in employees]

def get_organizations_for_dropdown():
    """Получает организации для выпадающего списка"""
    organizations = get_organizations()
    return [f"{org['id']} - {org['name']}" for org in organizations]

# Главное приложение
def main_app():
    # Панель пользователя
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.markdown('<h1 class="main-header">✈️ Учет командировочных расходов</h1>', unsafe_allow_html=True)
    
    with col2:
        user_info = st.session_state.user
        # Обновляем стиль для темного фона с контрастным текстом
        st.markdown(f'''
            <div style="
                background: linear-gradient(135deg, #2c3e50, #34495e);
                color: white;
                padding: 12px;
                border-radius: 10px;
                border: 2px solid #3498db;
                text-align: center;
                font-weight: bold;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            ">
                <div style="font-size: 24px;">👤</div>
                <div style="font-size: 14px; margin-bottom: 5px;">{user_info["user_name"]}</div>
                <div style="
                    background: {{
                        'all': '#e74c3c',
                        'read_write': '#f39c12', 
                        'read_only': '#27ae60'
                    .get(user_info['permissions'], '#95a5a6')}};
                    color: white;
                    padding: 4px 8px;
                    border-radius: 15px;
                    font-size: 12px;
                    display: inline-block;
                ">{user_info["permissions"]}</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        if st.button("🚪 Выйти"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # Боковая панель навигации
    st.sidebar.title("Навигация")
    
    # Меню в зависимости от прав
    menu_items = ["📊 Обзор данных"]
    
    if has_permission('read'):
        menu_items.extend(["👥 Сотрудники", "🏢 Организации", "✈️ Командировки", "📈 Аналитика"])
    
    if has_permission('all'):  # admin only
        menu_items.append("⚙️ Управление пользователями")
    
    page = st.sidebar.radio("Выберите раздел:", menu_items)

    # Страницы приложения
    if page == "📊 Обзор данных":
        show_dashboard()
    elif page == "👥 Сотрудники":
        show_employees()
    elif page == "🏢 Организации":
        show_organizations()
    elif page == "✈️ Командировки":
        show_trips()
    elif page == "📈 Аналитика":
        show_analytics()
    elif page == "⚙️ Управление пользователями" and has_permission('all'):
        show_user_management()

# Страница: Обзор данных
def show_dashboard():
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
def show_employees():
    st.markdown('<h2 class="section-header">👥 Управление сотрудниками</h2>', unsafe_allow_html=True)
    
    if has_permission('write'):
        with st.expander("➕ Добавить нового сотрудника", expanded=True):
            with st.form("add_employee"):
                col1, col2 = st.columns(2)
                with col1:
                    full_name = st.text_input("ФИО*")
                    position = st.text_input("Должность*")
                with col2:
                    department = st.text_input("Отдел*")
                    phone = st.text_input("Телефон")
                
                if st.form_submit_button("🔒 Добавить сотрудника"):
                    if full_name and position and department:
                        save_employee(full_name, department, position, phone)
                        st.success("✅ Сотрудник добавлен! Данные зашифрованы.")
                        st.rerun()
                    else:
                        st.error("❌ Заполните обязательные поля")
    
    st.subheader("📋 Список сотрудников")
    employees = get_employees()
    
    if employees:
        df_employees = pd.DataFrame(employees)
        st.dataframe(df_employees, use_container_width=True, hide_index=True)
        
        if has_permission('all'):
            with st.expander("🗑️ Удалить сотрудника"):
                employee_to_delete = st.selectbox(
                    "Выберите сотрудника для удаления",
                    options=[f"{emp['id']} - {emp['full_name']}" for emp in employees]
                )
                if st.button("Удалить выбранного сотрудника"):
                    emp_id = employee_to_delete.split(" - ")[0]
                    execute_query("DELETE FROM employees WHERE employee_id = %s", (emp_id,))
                    st.success("Сотрудник удален!")
                    st.rerun()
    else:
        st.info("📭 Нет данных о сотрудниках")

# Страница: Организации (аналогично сотрудникам)
def show_organizations():
    st.markdown('<h2 class="section-header">🏢 Управление организациями</h2>', unsafe_allow_html=True)
    
    if has_permission('write'):
        with st.expander("➕ Добавить новую организацию", expanded=True):
            with st.form("add_organization"):
                name = st.text_input("Название организации*")
                address = st.text_area("Адрес")
                phone = st.text_input("Телефон")
                
                if st.form_submit_button("🔒 Добавить организацию"):
                    if name:
                        save_organization(name, address, phone)
                        st.success("✅ Организация добавлена! Данные зашифрованы.")
                        st.rerun()
                    else:
                        st.error("❌ Название организации обязательно")
    
    st.subheader("📋 Список организаций")
    organizations = get_organizations()
    
    if organizations:
        df_orgs = pd.DataFrame(organizations)
        st.dataframe(df_orgs, use_container_width=True, hide_index=True)
        
        if has_permission('all'):
            with st.expander("🗑️ Удалить организацию"):
                org_to_delete = st.selectbox(
                    "Выберите организацию для удаления",
                    options=[f"{org['id']} - {org['name']}" for org in organizations]
                )
                if st.button("Удалить выбранную организацию"):
                    org_id = org_to_delete.split(" - ")[0]
                    execute_query("DELETE FROM organizations WHERE organization_id = %s", (org_id,))
                    st.success("Организация удалена!")
                    st.rerun()
    else:
        st.info("📭 Нет данных об организациях")

# Страница: Командировки (аналогично)
def show_trips():
    st.markdown('<h2 class="section-header">✈️ Управление командировками</h2>', unsafe_allow_html=True)
    
    if has_permission('write'):
        with st.expander("➕ Добавить новую командировку", expanded=True):
            with st.form("add_trip"):
                col1, col2 = st.columns(2)
                
                with col1:
                    departure_date = st.date_input("Дата выезда", datetime.now())
                    days = st.number_input("Количество дней*", min_value=1, value=1)
                    per_diem = st.number_input("Суточные расходы*", min_value=0.0, value=0.0, step=100.0)
                
                with col2:
                    employees = get_employees_for_dropdown()
                    organizations = get_organizations_for_dropdown()
                    
                    employee_selection = st.selectbox("Сотрудник*", options=employees) if employees else None
                    organization_selection = st.selectbox("Организация*", options=organizations) if organizations else None
                    ticket_price = st.number_input("Стоимость билетов*", min_value=0.0, value=0.0, step=500.0)
                
                if st.form_submit_button("🔒 Добавить командировку"):
                    if employee_selection and organization_selection:
                        emp_id = employee_selection.split(" - ")[0]
                        org_id = organization_selection.split(" - ")[0]
                        save_trip(departure_date, emp_id, org_id, days, per_diem, ticket_price)
                        st.success("✅ Командировка добавлена! Данные зашифрованы.")
                        st.rerun()
                    else:
                        st.error("❌ Заполните все обязательные поля")
    
    st.subheader("📋 Список командировок")
    trips = get_trips()
    
    if trips:
        df_trips = pd.DataFrame([{
            'ID': trip['id'],
            'Дата': trip['departure_date'],
            'Сотрудник': trip['employee_name'],
            'Организация': trip['organization_name'],
            'Дни': trip['days'],
            'Суточные': f"{float(trip['per_diem']):.2f} ₽",
            'Билеты': f"{float(trip['ticket_price']):.2f} ₽",
            'Общая сумма': f"{float(trip['total_cost']):.2f} ₽"
        } for trip in trips])
        st.dataframe(df_trips, use_container_width=True, hide_index=True)
        
        if has_permission('all'):
            with st.expander("🗑️ Удалить командировку"):
                trip_to_delete = st.selectbox(
                    "Выберите командировку для удаления",
                    options=[f"{trip['id']} - {trip['employee_name']} -> {trip['organization_name']}" for trip in trips]
                )
                if st.button("Удалить выбранную командировку"):
                    trip_id = trip_to_delete.split(" - ")[0]
                    execute_query("DELETE FROM trips WHERE trip_id = %s", (trip_id,))
                    st.success("Командировка удалена!")
                    st.rerun()
    else:
        st.info("📭 Нет данных о командировках")

# Страница: Аналитика
def show_analytics():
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

# Страница: Управление пользователями (только для admin)
def show_user_management():
    st.markdown('<h2 class="section-header">⚙️ Управление пользователями</h2>', unsafe_allow_html=True)
    
    # Создание нового пользователя
    with st.expander("➕ Создать нового пользователя", expanded=True):
        with st.form("create_user"):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Имя пользователя*", placeholder="Введите логин")
                new_password = st.text_input("Пароль*", type="password", placeholder="Введите пароль")
            with col2:
                confirm_password = st.text_input("Подтвердите пароль*", type="password", placeholder="Повторите пароль")
                user_role = st.selectbox("Роль*", ["admin", "manager", "viewer"], 
                                       help="admin - полный доступ, manager - чтение/запись, viewer - только просмотр")
            
            st.caption("* - обязательные поля")
            
            if st.form_submit_button("🎯 Создать пользователя", use_container_width=True):
                if new_username and new_password and confirm_password:
                    if new_password == confirm_password:
                        if len(new_password) >= 4:
                            try:
                                # Хешируем пароль
                                hashed_password = bcrypt.hashpw(
                                    new_password.encode('utf-8'), 
                                    bcrypt.gensalt()
                                ).decode('utf-8')
                                
                                # Используем хранимую процедуру
                                execute_query(
                                    "SELECT create_user_with_role(%s, %s, %s)",
                                    (new_username, hashed_password, user_role)
                                )
                                
                                st.success(f"✅ Пользователь '{new_username}' успешно создан с ролью '{user_role}'!")
                                st.rerun()
                                
                            except Exception as e:
                                error_msg = str(e)
                                if "уже существует" in error_msg:
                                    st.error(f"❌ Пользователь с именем '{new_username}' уже существует")
                                elif "Роль" in error_msg:
                                    st.error("❌ Ошибка: указанная роль не найдена")
                                else:
                                    st.error(f"❌ Ошибка при создании пользователя: {error_msg}")
                        else:
                            st.error("❌ Пароль должен содержать минимум 4 символа")
                    else:
                        st.error("❌ Пароли не совпадают")
                else:
                    st.error("❌ Заполните все обязательные поля")
    
    # Разделитель
    st.markdown("---")
    
    # Список пользователей
    st.subheader("📋 Список пользователей")
    
    # Обновляем список пользователей
    users = fetch_data("""
        SELECT u.user_id, u.user_name, r.role_name, u.user_passwd
        FROM users u 
        JOIN user_roles ur ON u.user_id = ur.user_id 
        JOIN roles r ON ur.role_id = r.role_id
        ORDER BY u.user_name
    """)
    
    if users:
        # Красивое отображение пользователей
        for user_id, username, role, password_hash in users:
            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
            
            with col1:
                st.write(f"**👤 {username}**")
            
            with col2:
                role_color = {
                    'admin': '🔴',
                    'manager': '🟡', 
                    'viewer': '🟢'
                }
                st.write(f"{role_color.get(role, '⚪')} **{role}**")
            
            with col3:
                # Кнопка смены пароля
                if st.button("🔑 Сменить", key=f"change_{user_id}", use_container_width=True):
                    st.session_state[f'change_pass_{user_id}'] = True
            
            with col4:
                # Кнопка удаления (только если это не последний админ)
                if user_id != 1:  # Не позволяем удалить первого админа
                    if st.button("🗑️ Удалить", key=f"delete_{user_id}", use_container_width=True):
                        delete_user(user_id)
                else:
                    st.button("🚫 Заблок.", key=f"lock_{user_id}", disabled=True, 
                             help="Нельзя удалить основного администратора")
            
            # Форма смены пароля
            if st.session_state.get(f'change_pass_{user_id}', False):
                with st.form(f"change_password_{user_id}"):
                    st.write(f"Смена пароля для пользователя: **{username}**")
                    new_pass = st.text_input("Новый пароль", type="password", key=f"new_pass_{user_id}")
                    confirm_pass = st.text_input("Подтвердите пароль", type="password", key=f"confirm_pass_{user_id}")
                    
                    col5, col6 = st.columns(2)
                    with col5:
                        if st.form_submit_button("💾 Сохранить", use_container_width=True):
                            if new_pass and new_pass == confirm_pass:
                                if len(new_pass) >= 4:
                                    change_user_password(user_id, new_pass)
                                else:
                                    st.error("Пароль должен содержать минимум 4 символа")
                            else:
                                st.error("Пароли не совпадают")
                    
                    with col6:
                        if st.form_submit_button("❌ Отмена", use_container_width=True):
                            st.session_state[f'change_pass_{user_id}'] = False
                            st.rerun()
                
                st.markdown("---")
        
        # Статистика
        st.info(f"**Всего пользователей:** {len(users)}")
        
    else:
        st.warning("📭 Нет зарегистрированных пользователей")

# Дополнительные функции
def delete_user(user_id):
    """Удаление пользователя"""
    try:
        execute_query("DELETE FROM users WHERE user_id = %s", (user_id,))
        st.success("✅ Пользователь успешно удален!")
        st.rerun()
    except Exception as e:
        st.error(f"❌ Ошибка при удалении пользователя: {e}")

def change_user_password(user_id, new_password):
    """Смена пароля пользователя"""
    try:
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        execute_query(
            "UPDATE users SET user_passwd = %s WHERE user_id = %s",
            (hashed_password, user_id)
        )
        st.success("✅ Пароль успешно изменен!")
        st.session_state[f'change_pass_{user_id}'] = False
        st.rerun()
    except Exception as e:
        st.error(f"❌ Ошибка при смене пароля: {e}")

# Главная функция
def main():
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        login_page()
    else:
        main_app()

if __name__ == "__main__":
    main()