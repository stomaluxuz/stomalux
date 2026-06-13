from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_cors import CORS
from functools import wraps
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'dental_clinic_secret_key_2024'
CORS(app)

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    print('📦 Создаю базу данных...')
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT DEFAULT 'doctor',
            doctor_id INTEGER,
            is_active INTEGER DEFAULT 1,
            can_patients_view INTEGER DEFAULT 1,
            can_patients_add INTEGER DEFAULT 0,
            can_patients_edit INTEGER DEFAULT 0,
            can_patients_delete INTEGER DEFAULT 0,
            can_payment_accept INTEGER DEFAULT 0,
            can_finance_view INTEGER DEFAULT 0,
            can_finance_edit INTEGER DEFAULT 0,
            can_salary_pay INTEGER DEFAULT 0,
            can_schedule_view INTEGER DEFAULT 1,
            can_schedule_edit INTEGER DEFAULT 0,
            can_treatment_create INTEGER DEFAULT 0,
            can_ortho_view INTEGER DEFAULT 0,
            can_ortho_create INTEGER DEFAULT 0,
            can_ortho_status INTEGER DEFAULT 0,
            can_ortho_close INTEGER DEFAULT 0,
            can_reports_view INTEGER DEFAULT 0,
            can_settings INTEGER DEFAULT 0,
            can_users_manage INTEGER DEFAULT 0,
            can_print INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            specialty TEXT,
            phone TEXT,
            cabinet INTEGER,
            therapy_percent REAL DEFAULT 0,
            surgery_percent REAL DEFAULT 0,
            ortho_percent REAL DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS technicians (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            specialty TEXT,
            phone TEXT,
            laboratory TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            base_price REAL DEFAULT 0,
            technician_price REAL DEFAULT 0,
            description TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS patients (
            id TEXT PRIMARY KEY,
            status TEXT DEFAULT 'Активный',
            full_name TEXT NOT NULL,
            birth_date TEXT,
            gender TEXT,
            passport TEXT,
            address TEXT,
            phone TEXT,
            email TEXT,
            allergies TEXT DEFAULT 'Нет',
            diseases TEXT DEFAULT 'Нет',
            source TEXT,
            notes TEXT,
            pregnancy TEXT DEFAULT 'Нет',
            cardiovascular TEXT DEFAULT 'Нет',
            diabetes TEXT DEFAULT 'Нет',
            hepatitis TEXT DEFAULT 'Нет',
            kidney TEXT DEFAULT 'Нет',
            other_diseases TEXT,
            medications TEXT,
            bleeding TEXT DEFAULT 'Нет',
            gum_bleeding TEXT DEFAULT 'Нет',
            herpes TEXT DEFAULT 'Нет',
            anesthesia TEXT DEFAULT 'Нормально',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT
        );
        
        CREATE TABLE IF NOT EXISTS anamnesis_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            field_name TEXT UNIQUE,
            question TEXT,
            has_details INTEGER DEFAULT 0,
            detail_label TEXT,
            detail_type TEXT DEFAULT 'text',
            order_num INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1
        );
        
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            doctor_id INTEGER,
            appointment_date TEXT,
            start_time TEXT,
            end_time TEXT,
            duration INTEGER DEFAULT 30,
            type TEXT,
            reason TEXT,
            status TEXT DEFAULT 'scheduled',
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS treatments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            doctor_id INTEGER,
            treatment_date TEXT,
            diagnosis TEXT,
            notes TEXT,
            status TEXT DEFAULT 'in_progress',
            total REAL DEFAULT 0,
            paid REAL DEFAULT 0,
            debt REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS treatment_services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            treatment_id INTEGER,
            service_id INTEGER,
            tooth_number TEXT,
            quantity INTEGER DEFAULT 1,
            price REAL,
            total REAL
        );
        
        CREATE TABLE IF NOT EXISTS patient_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            treatment_id INTEGER,
            amount REAL,
            payment_type TEXT,
            category TEXT DEFAULT 'treatment',
            payment_date TEXT DEFAULT (datetime('now','localtime')),
            notes TEXT
        );
        
        CREATE TABLE IF NOT EXISTS doctor_earnings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER,
            amount REAL,
            status TEXT DEFAULT 'paid',
            paid_date TEXT DEFAULT (datetime('now','localtime')),
            paid_amount REAL,
            payment_type TEXT
        );
        
        CREATE TABLE IF NOT EXISTS orthopedics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            doctor_id INTEGER,
            technician_id INTEGER,
            total REAL DEFAULT 0,
            status TEXT DEFAULT 'pending',
            order_date TEXT,
            due_date TEXT,
            completion_date TEXT,
            closed_date TEXT,
            closed_by INTEGER,
            notes TEXT
        );
        
        CREATE TABLE IF NOT EXISTS orthopedic_services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            orthopedic_id INTEGER,
            service_id INTEGER,
            tooth_number TEXT,
            quantity INTEGER DEFAULT 1,
            price REAL,
            technician_price REAL,
            total REAL
        );
        
        CREATE TABLE IF NOT EXISTS technician_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            technician_id INTEGER,
            orthopedic_id INTEGER,
            amount REAL,
            paid_date TEXT DEFAULT (datetime('now','localtime')),
            payment_type TEXT
        );
        
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_date TEXT DEFAULT (datetime('now','localtime')),
            amount REAL,
            category TEXT,
            receiver TEXT,
            notes TEXT
        );
        
        CREATE TABLE IF NOT EXISTS clinic_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE,
            value TEXT
        );
        
        CREATE TABLE IF NOT EXISTS db_version (
            version INTEGER
        );
        
        CREATE TABLE IF NOT EXISTS user_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT,
            details TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        
        CREATE TABLE IF NOT EXISTS patient_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            user_id INTEGER,
            type TEXT DEFAULT 'note',
            content TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
    ''')
    
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''INSERT INTO users (login, password, full_name, role, 
            can_patients_view, can_patients_add, can_patients_edit, can_patients_delete,
            can_payment_accept, can_finance_view, can_finance_edit, can_salary_pay,
            can_schedule_view, can_schedule_edit, can_treatment_create,
            can_ortho_view, can_ortho_create, can_ortho_status, can_ortho_close,
            can_reports_view, can_settings, can_users_manage, can_print)
            VALUES ('admin', '123', 'Администратор', 'admin',
            1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1)''')
        conn.commit()
        print('👑 admin / 123 создан')
    
    cursor.execute("SELECT COUNT(*) FROM services")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO services (name, category) VALUES ('Консультация', 'therapy')")
        cursor.execute("INSERT INTO services (name, category) VALUES ('Лечение кариеса', 'therapy')")
        cursor.execute("INSERT INTO services (name, category) VALUES ('Удаление зуба', 'surgery')")
        cursor.execute("INSERT INTO services (name, category, technician_price) VALUES ('Коронка металлокерамика', 'orthopedics', 2000000)")
        cursor.execute("INSERT INTO services (name, category, technician_price) VALUES ('Коронка цирконий', 'orthopedics', 3500000)")
        conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM anamnesis_questions")
    if cursor.fetchone()[0] == 0:
        questions = [
            ('general', 'allergies', 'Аллергия на лекарства', 1, 'На какие препараты?', 'text', 1),
            ('general', 'pregnancy', 'Беременность', 1, 'Месяц беременности', 'select', 2),
            ('general', 'cardiovascular', 'Сердечно-сосудистые заболевания', 1, 'Какие именно?', 'text', 3),
            ('general', 'diabetes', 'Диабет', 1, 'Тип диабета / Инсулин?', 'text', 4),
            ('general', 'hepatitis', 'Гепатит', 1, 'Какой тип?', 'select', 5),
            ('general', 'kidney', 'Заболевания почек', 1, 'Какие именно?', 'text', 6),
            ('general', 'other_diseases', 'Другие заболевания', 0, '', 'text', 7),
            ('general', 'medications', 'Принимаемые лекарства', 0, '', 'text', 8),
            ('dental', 'bleeding', 'Кровотечения после удаления', 0, '', 'text', 9),
            ('dental', 'gum_bleeding', 'Кровоточивость дёсен', 0, '', 'text', 10),
            ('dental', 'herpes', 'Герпес', 1, 'Как часто появляется?', 'text', 11),
            ('dental', 'anesthesia', 'Обезболивание (анестезия)', 0, '', 'select', 12),
        ]
        for q in questions: cursor.execute('INSERT INTO anamnesis_questions (category, field_name, question, has_details, detail_label, detail_type, order_num) VALUES (?,?,?,?,?,?,?)', q)
        conn.commit()
    
    cursor.execute("INSERT OR IGNORE INTO clinic_settings (key, value) VALUES ('clinic_name', 'STOMALUX')")
    cursor.execute("INSERT OR IGNORE INTO clinic_settings (key, value) VALUES ('clinic_phone', '')")
    cursor.execute("INSERT OR IGNORE INTO clinic_settings (key, value) VALUES ('clinic_address', '')")
    cursor.execute("INSERT OR IGNORE INTO clinic_settings (key, value) VALUES ('app_password', '123')")
    
    cursor.execute("SELECT COUNT(*) FROM db_version")
    if cursor.fetchone()[0] == 0: cursor.execute("INSERT INTO db_version (version) VALUES (9)")
    
    conn.commit()
    conn.close()
    print('✅ База данных готова!')

def migrate_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS db_version (version INTEGER)')
    cursor.execute('SELECT COALESCE(MAX(version), 0) FROM db_version'); v = cursor.fetchone()[0]
    
    if v < 1:
        try:
            cursor.execute("ALTER TABLE doctors ADD COLUMN therapy_percent REAL DEFAULT 30")
            cursor.execute("ALTER TABLE doctors ADD COLUMN surgery_percent REAL DEFAULT 35")
            cursor.execute("ALTER TABLE doctors ADD COLUMN ortho_percent REAL DEFAULT 25")
        except: pass
        cursor.execute("INSERT INTO db_version (version) VALUES (1)")
    if v < 2:
        try:
            for col in ['pregnancy','cardiovascular','diabetes','hepatitis','kidney','other_diseases','medications','bleeding','gum_bleeding','herpes','anesthesia']:
                cursor.execute(f"ALTER TABLE patients ADD COLUMN {col} TEXT DEFAULT 'Нет'")
        except: pass
        cursor.execute("INSERT INTO db_version (version) VALUES (2)")
    if v < 3:
        try:
            cursor.execute("ALTER TABLE orthopedics ADD COLUMN closed_date TEXT")
            cursor.execute("ALTER TABLE orthopedics ADD COLUMN closed_by INTEGER")
        except: pass
        cursor.execute("INSERT INTO db_version (version) VALUES (3)")
    if v < 4:
        cursor.execute('''CREATE TABLE IF NOT EXISTS anamnesis_questions (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, field_name TEXT UNIQUE, question TEXT, has_details INTEGER DEFAULT 0, detail_label TEXT, detail_type TEXT DEFAULT 'text', order_num INTEGER DEFAULT 0, is_active INTEGER DEFAULT 1)''')
        cursor.execute("INSERT INTO db_version (version) VALUES (4)")
    if v < 5:
        try:
            for col in ['can_patients_view','can_patients_add','can_patients_edit','can_patients_delete','can_payment_accept','can_finance_view','can_finance_edit','can_salary_pay','can_schedule_view','can_schedule_edit','can_treatment_create','can_ortho_view','can_ortho_create','can_ortho_status','can_ortho_close','can_reports_view','can_settings','can_users_manage','can_print']:
                cursor.execute(f"ALTER TABLE users ADD COLUMN {col} INTEGER DEFAULT 0")
        except: pass
        cursor.execute("INSERT INTO db_version (version) VALUES (5)")
    if v < 6:
        try: cursor.execute("ALTER TABLE patient_payments ADD COLUMN category TEXT DEFAULT 'treatment'")
        except: pass
        cursor.execute("INSERT INTO db_version (version) VALUES (6)")
    if v < 7:
        cursor.execute('''CREATE TABLE IF NOT EXISTS orthopedic_services (id INTEGER PRIMARY KEY AUTOINCREMENT, orthopedic_id INTEGER, service_id INTEGER, tooth_number TEXT, quantity INTEGER DEFAULT 1, price REAL, technician_price REAL, total REAL)''')
        cursor.execute("PRAGMA table_info(orthopedics)")
        columns = [col[1] for col in cursor.fetchall()]
        if 'service_id' in columns:
            cursor.execute('''INSERT INTO orthopedic_services (orthopedic_id, service_id, tooth_number, quantity, price, technician_price, total)
                            SELECT id, service_id, tooth_number, quantity, price, technician_price, total FROM orthopedics''')
            conn.commit()
        cursor.execute("INSERT INTO db_version (version) VALUES (7)")
    if v < 8:
        cursor.execute('''CREATE TABLE IF NOT EXISTS user_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT, details TEXT, created_at TEXT DEFAULT (datetime('now','localtime')))''')
        cursor.execute("INSERT INTO db_version (version) VALUES (8)")
    if v < 9:
        cursor.execute('''CREATE TABLE IF NOT EXISTS patient_notes (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id TEXT, user_id INTEGER, type TEXT DEFAULT 'note', content TEXT, created_at TEXT DEFAULT (datetime('now','localtime')))''')
        cursor.execute("INSERT INTO db_version (version) VALUES (9)")
        print('✅ v9 (заметки и рецепты)')
    
    conn.commit()
    conn.close()

if not os.path.exists(DATABASE): init_db()
else:
    migrate_db()
    conn = sqlite3.connect(DATABASE); cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE login='admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''INSERT INTO users (login, password, full_name, role, can_patients_view, can_patients_add, can_patients_edit, can_patients_delete, can_payment_accept, can_finance_view, can_finance_edit, can_salary_pay, can_schedule_view, can_schedule_edit, can_treatment_create, can_ortho_view, can_ortho_create, can_ortho_status, can_ortho_close, can_reports_view, can_settings, can_users_manage, can_print) VALUES ('admin', '123', 'Администратор', 'admin', 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1)''')
        conn.commit(); print('👑 admin / 123 добавлен')
    conn.close()

# ========== ДЕКОРАТОРЫ ==========
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session: return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

def has_permission(permission):
    if 'user_id' not in session: return False
    if session.get('role') == 'admin': return True
    conn = get_db(); cursor = conn.cursor()
    cursor.execute(f'SELECT {permission} FROM users WHERE id = ?', (session['user_id'],))
    row = cursor.fetchone(); conn.close()
    return row is not None and row[0] == 1

def permission_required(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not has_permission(permission): return 'Доступ запрещён', 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_setting(key):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT value FROM clinic_settings WHERE key = ?', (key,))
    row = cursor.fetchone(); conn.close()
    return row[0] if row else ''

def get_current_user_name():
    if 'user_id' not in session: return ''
    user_name = session.get('user_name', '')
    if user_name: return user_name
    try:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('SELECT full_name FROM users WHERE id = ?', (session['user_id'],))
        row = cursor.fetchone(); conn.close()
        if row: session['user_name'] = row['full_name']; return row['full_name']
    except: pass
    return ''

def log_action(action, details=''):
    try:
        user_id = session.get('user_id', 0)
        conn = get_db(); cursor = conn.cursor()
        cursor.execute("INSERT INTO user_logs (user_id, action, details) VALUES (?, ?, ?)", (user_id, action, str(details)))
        conn.commit(); conn.close()
    except: pass

# ========== СТРАНИЦЫ ==========
@app.route('/')
def login_page(): return render_template('login.html', clinic_name=get_setting('clinic_name') or 'STOMALUX')

@app.route('/login', methods=['POST'])
def login():
    login_val = request.form.get('login', '').strip(); password_val = request.form.get('password', '').strip()
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE login = ? AND password = ? AND is_active = 1', (login_val, password_val))
    user = cursor.fetchone(); conn.close()
    if user:
        session['user_id'] = user['id']; session['user_name'] = user['full_name']
        session['role'] = user['role']; session['doctor_id'] = user['doctor_id']
        log_action('login', f'Пользователь {user["full_name"]} вошёл в систему')
        return redirect(url_for('main_page'))
    return render_template('login.html', error='Неверный логин или пароль', clinic_name=get_setting('clinic_name') or 'STOMALUX')

@app.route('/logout')
def logout():
    log_action('logout', f'Пользователь {session.get("user_name","")} вышел')
    session.clear(); return redirect(url_for('login_page'))

@app.route('/main')
@login_required
def main_page():
    conn = get_db(); cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('SELECT COUNT(*) FROM patients'); pc = cursor.fetchone()[0]
    cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE date(payment_date) = ?', (today,)); rev = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM appointments WHERE appointment_date = ?', (today,)); ac = cursor.fetchone()[0]
    cursor.execute('''SELECT a.*, p.full_name as patient_name, d.full_name as doctor_name
                    FROM appointments a JOIN patients p ON a.patient_id = p.id JOIN doctors d ON a.doctor_id = d.id
                    WHERE a.appointment_date = ? ORDER BY a.start_time LIMIT 10''', (today,))
    apps = [dict(row) for row in cursor.fetchall()]
    ms = datetime.now().strftime('%Y-%m-01')
    cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE date(payment_date) >= ?', (ms,)); mr = cursor.fetchone()[0]
    cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE date(expense_date) >= ?', (ms,)); me = cursor.fetchone()[0]
    cursor.execute('''
        SELECT d.full_name,
            COALESCE(t_income.total, 0) + COALESCE(o_income.total, 0) as total
        FROM doctors d
        LEFT JOIN (
            SELECT t.doctor_id, COALESCE(SUM(pp.amount), 0) as total
            FROM treatments t JOIN patient_payments pp ON pp.treatment_id = t.id AND pp.category = 'treatment' AND date(pp.payment_date) = ?
            GROUP BY t.doctor_id
        ) t_income ON d.id = t_income.doctor_id
        LEFT JOIN (
            SELECT o.doctor_id, COALESCE(SUM(pp.amount), 0) as total
            FROM orthopedics o JOIN patient_payments pp ON pp.treatment_id = o.id AND pp.category = 'ortho' AND date(pp.payment_date) = ?
            GROUP BY o.doctor_id
        ) o_income ON d.id = o_income.doctor_id
        WHERE d.is_active = 1 ORDER BY total DESC
    ''', (today, today))
    doctor_income = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return render_template('main.html', patients_count=pc, revenue=rev, appointments=apps, appointments_count=ac, month_revenue=mr, month_expenses=me, today=today, doctor_income=doctor_income, user_name=get_current_user_name())

@app.route('/patients')
@login_required
@permission_required('can_patients_view')
def patients_page(): return render_template('patients.html', user_name=get_current_user_name())

@app.route('/patient/add')
@login_required
@permission_required('can_patients_add')
def add_patient_page():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("SELECT * FROM anamnesis_questions WHERE is_active=1 ORDER BY order_num")
    questions = [dict(row) for row in cursor.fetchall()]; conn.close()
    return render_template('add_patient.html', questions=questions, user_name=get_current_user_name())

@app.route('/patient/<patient_id>')
@login_required
@permission_required('can_patients_view')
def patient_card(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
    patient = cursor.fetchone()
    if not patient: conn.close(); return 'Пациент не найден', 404
    pd = dict(patient)
    
    cursor.execute('''SELECT t.*, d.full_name as doctor_name FROM treatments t 
                    LEFT JOIN doctors d ON t.doctor_id = d.id 
                    WHERE t.patient_id = ? ORDER BY t.treatment_date DESC''', (patient_id,))
    treatments = [dict(row) for row in cursor.fetchall()]
    for t in treatments:
        cursor.execute('''SELECT ts.*, s.name as service_name FROM treatment_services ts 
                        JOIN services s ON ts.service_id = s.id WHERE ts.treatment_id = ?''', (t['id'],))
        t['services'] = [dict(s) for s in cursor.fetchall()]
    
    cursor.execute('SELECT * FROM patient_payments WHERE patient_id = ? ORDER BY payment_date DESC', (patient_id,))
    payments = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute('''SELECT o.*, t.full_name as technician_name, d.full_name as doctor_name
                    FROM orthopedics o LEFT JOIN technicians t ON o.technician_id = t.id
                    LEFT JOIN doctors d ON o.doctor_id = d.id WHERE o.patient_id = ? ORDER BY o.order_date DESC''', (patient_id,))
    ortho = []
    for row in cursor.fetchall():
        o = dict(row)
        cursor.execute('''SELECT os.*, s.name as service_name FROM orthopedic_services os 
                        JOIN services s ON os.service_id = s.id WHERE os.orthopedic_id = ?''', (o['id'],))
        o['services'] = [dict(s) for s in cursor.fetchall()]
        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE treatment_id = ? AND category = 'ortho'", (o['id'],))
        o['paid'] = cursor.fetchone()[0]; o['debt'] = (o['total'] or 0) - o['paid']
        ortho.append(o)
    
    cursor.execute('''SELECT pn.*, u.full_name as user_name FROM patient_notes pn 
                    LEFT JOIN users u ON pn.user_id = u.id 
                    WHERE pn.patient_id = ? ORDER BY pn.created_at DESC''', (patient_id,))
    notes = [dict(row) for row in cursor.fetchall()]
    
    tc = sum(t['total'] or 0 for t in treatments) + sum(o['total'] or 0 for o in ortho)
    tp = sum(p['amount'] or 0 for p in payments)
    conn.close()
    return render_template('patient_card.html', patient=pd, treatments=treatments, payments=payments, 
                          orthopedics=ortho, total_cost=tc, total_paid=tp, debt=tc-tp, notes=notes, 
                          user_name=get_current_user_name())

@app.route('/patient/<patient_id>/edit')
@login_required
@permission_required('can_patients_edit')
def edit_patient_page(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
    patient = cursor.fetchone()
    if not patient: conn.close(); return 'Пациент не найден', 404
    cursor.execute("SELECT * FROM anamnesis_questions WHERE is_active=1 ORDER BY order_num")
    questions = [dict(row) for row in cursor.fetchall()]; conn.close()
    return render_template('edit_patient.html', patient=dict(patient), questions=questions, user_name=get_current_user_name())

@app.route('/patient/<patient_id>/payment')
@login_required
@permission_required('can_payment_accept')
def payment_page(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
    patient = cursor.fetchone()
    if not patient: conn.close(); return 'Пациент не найден', 404
    cursor.execute('SELECT COALESCE(SUM(total), 0) FROM treatments WHERE patient_id = ?', (patient_id,)); tc = cursor.fetchone()[0]
    cursor.execute('SELECT COALESCE(SUM(total), 0) FROM orthopedics WHERE patient_id = ?', (patient_id,)); tc += cursor.fetchone()[0]
    cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE patient_id = ?', (patient_id,)); tp = cursor.fetchone()[0]
    conn.close()
    return render_template('payment.html', patient=dict(patient), debt=tc-tp, user_name=get_current_user_name())

@app.route('/schedule')
@login_required
@permission_required('can_schedule_view')
def schedule_page(): return render_template('schedule.html', user_name=get_current_user_name())

@app.route('/treatment')
@login_required
@permission_required('can_treatment_create')
def treatment_page(): return render_template('treatment.html', user_name=get_current_user_name())

@app.route('/orthopedics')
@login_required
@permission_required('can_ortho_view')
def orthopedics_page(): return render_template('orthopedics.html', user_name=get_current_user_name())

@app.route('/finance')
@login_required
@permission_required('can_finance_view')
def finance_page(): return render_template('finance.html', user_name=get_current_user_name())

@app.route('/reports')
@login_required
@permission_required('can_reports_view')
def reports_page():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone(); conn.close()
    permissions = {col: user[col] for col in user.keys() if col.startswith('can_')}
    return render_template('reports.html', role=session.get('role'), permissions=permissions, user_name=get_current_user_name())

@app.route('/settings')
@login_required
@permission_required('can_settings')
def settings_page(): return render_template('settings.html', user_name=get_current_user_name())

# ========== API ПАЦИЕНТЫ ==========
@app.route('/api/patients/search')
@login_required
@permission_required('can_patients_view')
def api_search_patients():
    q = request.args.get('q', '')
    conn = get_db(); cursor = conn.cursor()
    if q: cursor.execute('SELECT * FROM patients WHERE full_name LIKE ? OR phone LIKE ? OR id LIKE ? ORDER BY created_at DESC LIMIT 20', (f'%{q}%', f'%{q}%', f'%{q}%'))
    else: cursor.execute('SELECT * FROM patients ORDER BY created_at DESC LIMIT 50')
    patients = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'patients': patients})

@app.route('/api/patients/add', methods=['POST'])
@login_required
@permission_required('can_patients_add')
def api_add_patient():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute("SELECT id FROM patients ORDER BY id DESC LIMIT 1")
        last = cursor.fetchone(); num = int(last[0].replace('PAT-', '')) + 1 if last else 1; pid = f'PAT-{num:03d}'
        cursor.execute('''INSERT INTO patients (id, full_name, birth_date, gender, passport, address, phone, email, allergies, diseases, source, notes, pregnancy, cardiovascular, diabetes, hepatitis, kidney, other_diseases, medications, bleeding, gum_bleeding, herpes, anesthesia) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                     (pid, data.get('full_name'), data.get('birth_date'), data.get('gender'), data.get('passport'), data.get('address'), data.get('phone'), data.get('email'), data.get('allergies','Нет'), data.get('diseases','Нет'), data.get('source'), data.get('notes'), data.get('pregnancy','Нет'), data.get('cardiovascular','Нет'), data.get('diabetes','Нет'), data.get('hepatitis','Нет'), data.get('kidney','Нет'), data.get('other_diseases'), data.get('medications'), data.get('bleeding','Нет'), data.get('gum_bleeding','Нет'), data.get('herpes','Нет'), data.get('anesthesia','Нормально')))
        conn.commit(); conn.close()
        log_action('create_patient', f'Создан пациент {pid}: {data.get("full_name")}')
        return jsonify({'success': True, 'patient_id': pid, 'message': 'Пациент зарегистрирован'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/patients/<pid>/update', methods=['POST'])
@login_required
@permission_required('can_patients_edit')
def api_update_patient(pid):
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('''UPDATE patients SET full_name=?, birth_date=?, gender=?, passport=?, address=?, phone=?, email=?, allergies=?, diseases=?, source=?, notes=?, pregnancy=?, cardiovascular=?, diabetes=?, hepatitis=?, kidney=?, other_diseases=?, medications=?, bleeding=?, gum_bleeding=?, herpes=?, anesthesia=?, updated_at=datetime('now','localtime') WHERE id=?''',
                     (data.get('full_name'), data.get('birth_date'), data.get('gender'), data.get('passport'), data.get('address'), data.get('phone'), data.get('email'), data.get('allergies','Нет'), data.get('diseases','Нет'), data.get('source'), data.get('notes'), data.get('pregnancy','Нет'), data.get('cardiovascular','Нет'), data.get('diabetes','Нет'), data.get('hepatitis','Нет'), data.get('kidney','Нет'), data.get('other_diseases'), data.get('medications'), data.get('bleeding','Нет'), data.get('gum_bleeding','Нет'), data.get('herpes','Нет'), data.get('anesthesia','Нормально'), pid))
        conn.commit(); conn.close()
        log_action('update_patient', f'Обновлён пациент {pid}')
        return jsonify({'success': True, 'message': 'Данные обновлены'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/patients/<pid>/delete', methods=['POST'])
@login_required
@permission_required('can_patients_delete')
def api_delete_patient(pid):
    try:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM treatments WHERE patient_id = ?', (pid,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return jsonify({'success': False, 'message': 'Нельзя удалить пациента с историей лечения'})
        cursor.execute('SELECT COUNT(*) FROM orthopedics WHERE patient_id = ?', (pid,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return jsonify({'success': False, 'message': 'Нельзя удалить пациента с ортопедическими заказами'})
        cursor.execute('DELETE FROM patient_payments WHERE patient_id = ?', (pid,))
        cursor.execute('DELETE FROM patient_notes WHERE patient_id = ?', (pid,))
        cursor.execute('DELETE FROM appointments WHERE patient_id = ?', (pid,))
        cursor.execute('DELETE FROM patients WHERE id = ?', (pid,))
        conn.commit(); conn.close()
        log_action('delete_patient', f'Удалён пациент {pid}')
        return jsonify({'success': True, 'message': 'Пациент удалён'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ========== API ЗАМЕТКИ И РЕЦЕПТЫ ==========
@app.route('/api/patient/<patient_id>/notes')
@login_required
def api_get_patient_notes(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('''SELECT pn.*, u.full_name as user_name FROM patient_notes pn 
                    LEFT JOIN users u ON pn.user_id = u.id 
                    WHERE pn.patient_id = ? ORDER BY pn.created_at DESC''', (patient_id,))
    notes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'notes': notes})

@app.route('/api/patient/<patient_id>/notes/add', methods=['POST'])
@login_required
def api_add_patient_note(patient_id):
    try:
        data = request.json
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('''INSERT INTO patient_notes (patient_id, user_id, type, content) 
                        VALUES (?, ?, ?, ?)''',
                     (patient_id, session.get('user_id'), data.get('type', 'note'), data.get('content', '')))
        conn.commit()
        note_id = cursor.lastrowid
        conn.close()
        log_action('add_note', f'{"Рецепт" if data.get("type")=="prescription" else "Заметка"} для пациента {patient_id}')
        return jsonify({'success': True, 'note_id': note_id, 'message': 'Сохранено'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/patient/notes/<int:note_id>/delete', methods=['POST'])
@login_required
def api_delete_patient_note(note_id):
    try:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('DELETE FROM patient_notes WHERE id = ?', (note_id,))
        conn.commit(); conn.close()
        return jsonify({'success': True, 'message': 'Удалено'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ========== API ПОЛЬЗОВАТЕЛИ ==========
@app.route('/api/users')
@login_required
@permission_required('can_users_manage')
def api_get_users():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT id, login, full_name, role, is_active FROM users ORDER BY role, full_name')
    users = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'users': users})

@app.route('/api/users/add', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_add_user():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('''INSERT INTO users (login, password, full_name, role, can_patients_view, can_patients_add, can_patients_edit, can_patients_delete, can_payment_accept, can_finance_view, can_finance_edit, can_salary_pay, can_schedule_view, can_schedule_edit, can_treatment_create, can_ortho_view, can_ortho_create, can_ortho_status, can_ortho_close, can_reports_view, can_settings, can_users_manage, can_print) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (data.get('login'), data.get('password'), data.get('full_name'), data.get('role'), data.get('can_patients_view',0), data.get('can_patients_add',0), data.get('can_patients_edit',0), data.get('can_patients_delete',0), data.get('can_payment_accept',0), data.get('can_finance_view',0), data.get('can_finance_edit',0), data.get('can_salary_pay',0), data.get('can_schedule_view',0), data.get('can_schedule_edit',0), data.get('can_treatment_create',0), data.get('can_ortho_view',0), data.get('can_ortho_create',0), data.get('can_ortho_status',0), data.get('can_ortho_close',0), data.get('can_reports_view',0), data.get('can_settings',0), data.get('can_users_manage',0), data.get('can_print',0)))
        conn.commit(); conn.close()
        log_action('create_user', f'Создан пользователь {data.get("login")}')
        return jsonify({'success': True, 'message': 'Пользователь создан'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/users/<int:uid>/delete', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_delete_user(uid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('DELETE FROM users WHERE id = ? AND role != ?', (uid, 'admin'))
    conn.commit(); conn.close()
    log_action('delete_user', f'Удалён пользователь ID:{uid}')
    return jsonify({'success': True, 'message': 'Пользователь удалён'})

# ========== API ВРАЧИ ==========
@app.route('/api/doctors')
def api_get_doctors():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM doctors WHERE is_active = 1 ORDER BY full_name')
    doctors = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'doctors': doctors})

@app.route('/api/doctors/add', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_add_doctor():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('INSERT INTO doctors (full_name, specialty, phone, cabinet, therapy_percent, surgery_percent, ortho_percent) VALUES (?,?,?,?,?,?,?)',
                     (data.get('full_name'), data.get('specialty'), data.get('phone'), data.get('cabinet'), data.get('therapy_percent',0), data.get('surgery_percent',0), data.get('ortho_percent',0)))
        conn.commit(); conn.close()
        log_action('create_doctor', f'Добавлен врач {data.get("full_name")}')
        return jsonify({'success': True, 'message': 'Врач добавлен'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/doctors/<int:did>/delete', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_delete_doctor(did):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('UPDATE doctors SET is_active = 0 WHERE id = ?', (did,))
    conn.commit(); conn.close()
    log_action('delete_doctor', f'Удалён врач ID:{did}')
    return jsonify({'success': True, 'message': 'Врач удалён'})

# ========== API ТЕХНИКИ ==========
@app.route('/api/technicians')
def api_get_technicians():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM technicians WHERE is_active = 1 ORDER BY full_name')
    techs = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'technicians': techs})

@app.route('/api/technicians/add', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_add_technician():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('INSERT INTO technicians (full_name, specialty, phone, laboratory) VALUES (?,?,?,?)', (data.get('full_name'), data.get('specialty'), data.get('phone'), data.get('laboratory')))
        conn.commit(); conn.close()
        log_action('create_technician', f'Добавлен техник {data.get("full_name")}')
        return jsonify({'success': True, 'message': 'Техник добавлен'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/technicians/<int:tid>/delete', methods=['POST'])
@login_required
@permission_required('can_users_manage')
def api_delete_technician(tid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('UPDATE technicians SET is_active = 0 WHERE id = ?', (tid,))
    conn.commit(); conn.close()
    log_action('delete_technician', f'Удалён техник ID:{tid}')
    return jsonify({'success': True, 'message': 'Техник удалён'})

# ========== API УСЛУГИ ==========
@app.route('/api/services')
def api_get_services():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM services WHERE is_active = 1 ORDER BY category, name')
    services = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'services': services})

@app.route('/api/services/add', methods=['POST'])
@login_required
@permission_required('can_settings')
def api_add_service():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('INSERT INTO services (name, category, base_price, technician_price, description) VALUES (?,?,?,?,?)', (data.get('name'), data.get('category'), data.get('base_price',0), data.get('technician_price',0), data.get('description')))
        conn.commit(); conn.close()
        log_action('create_service', f'Добавлена услуга {data.get("name")}')
        return jsonify({'success': True, 'message': 'Услуга добавлена'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/services/<int:sid>/delete', methods=['POST'])
@login_required
@permission_required('can_settings')
def api_delete_service(sid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('UPDATE services SET is_active = 0 WHERE id = ?', (sid,))
    conn.commit(); conn.close()
    log_action('delete_service', f'Удалена услуга ID:{sid}')
    return jsonify({'success': True, 'message': 'Услуга удалена'})

# ========== API НАСТРОЙКИ ==========
@app.route('/api/settings')
@login_required
@permission_required('can_settings')
def api_get_settings():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("SELECT * FROM clinic_settings")
    settings = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'settings': settings})

@app.route('/api/settings/save', methods=['POST'])
@login_required
@permission_required('can_settings')
def api_save_settings():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        for s in data['settings']: cursor.execute("INSERT OR REPLACE INTO clinic_settings (key, value) VALUES (?, ?)", (s['key'], s['value']))
        conn.commit(); conn.close()
        log_action('update_settings', 'Обновлены настройки клиники')
        return jsonify({'success': True, 'message': 'Настройки сохранены'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API АНАМНЕЗ ==========
@app.route('/api/anamnesis/questions')
@login_required
@permission_required('can_settings')
def api_get_anamnesis_questions():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("SELECT * FROM anamnesis_questions WHERE is_active=1 ORDER BY order_num")
    questions = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'questions': questions})

@app.route('/api/anamnesis/questions/save', methods=['POST'])
@login_required
@permission_required('can_settings')
def api_save_anamnesis_questions():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        for q in data['questions']: cursor.execute('UPDATE anamnesis_questions SET question=?, detail_label=? WHERE id=?', (q.get('question',''), q.get('detail_label',''), q['id']))
        conn.commit(); conn.close()
        return jsonify({'success': True, 'message': 'Вопросы обновлены'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API ЛЕЧЕНИЕ ==========
@app.route('/api/treatments/add', methods=['POST'])
@login_required
@permission_required('can_treatment_create')
def api_add_treatment():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        total = sum(s['total'] for s in data['services'])
        payments = data.get('payments', {}); total_paid = payments.get('cash',0)+payments.get('card',0)+payments.get('transfer',0)
        debt = total - total_paid
        cursor.execute('''INSERT INTO treatments (patient_id, doctor_id, treatment_date, diagnosis, total, paid, debt, status) VALUES (?, ?, datetime('now','localtime'), ?, ?, ?, ?, ?)''',
                     (data['patient_id'], data['doctor_id'], data.get('diagnosis',''), total, total_paid, debt, 'done' if debt<=0 else 'debt'))
        tid = cursor.lastrowid
        for s in data['services']: cursor.execute('INSERT INTO treatment_services (treatment_id, service_id, tooth_number, quantity, price, total) VALUES (?,?,?,?,?,?)', (tid, s['service_id'], s.get('tooth_number',''), s['quantity'], s['price'], s['total']))
        if payments.get('cash',0)>0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'cash','treatment')", (data['patient_id'], tid, payments['cash']))
        if payments.get('card',0)>0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'card','treatment')", (data['patient_id'], tid, payments['card']))
        if payments.get('transfer',0)>0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'transfer','treatment')", (data['patient_id'], tid, payments['transfer']))
        conn.commit(); conn.close()
        log_action('create_treatment', f'Лечение ID:{tid} пациент {data["patient_id"]} сумма {total}')
        return jsonify({'success': True, 'treatment_id': tid, 'message': 'Лечение сохранено'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/treatments/<int:tid>/delete', methods=['POST'])
@login_required
def api_delete_treatment(tid):
    try:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('DELETE FROM treatments WHERE id = ?', (tid,))
        cursor.execute('DELETE FROM treatment_services WHERE treatment_id = ?', (tid,))
        cursor.execute("DELETE FROM patient_payments WHERE treatment_id = ? AND category = 'treatment'", (tid,))
        conn.commit(); conn.close()
        log_action('delete_treatment', f'Удалено лечение ID:{tid}')
        return jsonify({'success': True, 'message': 'Лечение удалено'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API РЕДАКТИРОВАНИЕ ==========
@app.route('/api/treatments/<int:tid>')
@login_required
def api_get_treatment(tid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM treatments WHERE id = ?', (tid,))
    treatment = cursor.fetchone()
    if not treatment: conn.close(); return jsonify({'success': False, 'message': 'Не найдено'})
    cursor.execute('''SELECT ts.*, s.name as service_name FROM treatment_services ts JOIN services s ON ts.service_id = s.id WHERE ts.treatment_id = ?''', (tid,))
    services = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'treatment': dict(treatment), 'services': services})

@app.route('/api/treatments/<int:tid>/update', methods=['POST'])
@login_required
def api_update_treatment(tid):
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('UPDATE treatments SET diagnosis=?, notes=?, status=? WHERE id=?', (data.get('diagnosis',''), data.get('notes',''), data.get('status','in_progress'), tid))
        conn.commit(); conn.close()
        log_action('update_treatment', f'Обновлено лечение ID:{tid}')
        return jsonify({'success': True, 'message': 'Обновлено'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/orthopedics/<int:oid>')
@login_required
def api_get_orthopedic(oid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('''SELECT o.*, t.full_name as technician_name, d.full_name as doctor_name FROM orthopedics o LEFT JOIN technicians t ON o.technician_id = t.id LEFT JOIN doctors d ON o.doctor_id = d.id WHERE o.id = ?''', (oid,))
    order = cursor.fetchone()
    if not order: conn.close(); return jsonify({'success': False, 'message': 'Не найдено'})
    cursor.execute('''SELECT os.*, s.name as service_name FROM orthopedic_services os JOIN services s ON os.service_id = s.id WHERE os.orthopedic_id = ?''', (oid,))
    services = [dict(row) for row in cursor.fetchall()]
    result = dict(order); result['services'] = services
    conn.close()
    return jsonify({'success': True, 'order': result})

@app.route('/api/orthopedics/<int:oid>/update', methods=['POST'])
@login_required
def api_update_orthopedic(oid):
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('UPDATE orthopedics SET notes=?, due_date=?, status=? WHERE id=?', (data.get('notes',''), data.get('due_date',''), data.get('status','pending'), oid))
        conn.commit(); conn.close()
        log_action('update_ortho', f'Обновлён заказ ID:{oid}')
        return jsonify({'success': True, 'message': 'Обновлено'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API ОПЛАТА ==========
@app.route('/api/payments/add', methods=['POST'])
@login_required
@permission_required('can_payment_accept')
def api_add_payment():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        remaining = data['amount']
        cursor.execute('SELECT id, debt, total FROM treatments WHERE patient_id = ? AND debt > 0 ORDER BY treatment_date', (data['patient_id'],))
        treatments = cursor.fetchall()
        for t in treatments:
            if remaining <= 0: break
            t_debt = t['debt']
            if remaining >= t_debt:
                cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, notes, payment_date, category) VALUES (?,?,?,?,?,datetime('now','localtime'),'treatment')", (data['patient_id'], t['id'], t_debt, data['payment_type'], data.get('notes','')))
                cursor.execute('UPDATE treatments SET paid = total, debt = 0, status = ? WHERE id = ?', ('done', t['id'])); remaining -= t_debt
            else:
                cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, notes, payment_date, category) VALUES (?,?,?,?,?,datetime('now','localtime'),'treatment')", (data['patient_id'], t['id'], remaining, data['payment_type'], data.get('notes','')))
                new_debt = t_debt - remaining; new_paid = (t['total'] or 0) - new_debt
                cursor.execute('UPDATE treatments SET paid = ?, debt = ?, status = ? WHERE id = ?', (new_paid, new_debt, 'debt', t['id'])); remaining = 0
        if remaining > 0:
            cursor.execute('SELECT id, total FROM orthopedics WHERE patient_id = ?', (data['patient_id'],))
            for o in cursor.fetchall():
                if remaining <= 0: break
                cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE treatment_id = ? AND category = 'ortho'", (o['id'],)); paid = cursor.fetchone()[0]; debt = (o['total'] or 0) - paid
                if debt > 0: pay_amount = min(remaining, debt); cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, notes, payment_date, category) VALUES (?,?,?,?,?,datetime('now','localtime'),'ortho')", (data['patient_id'], o['id'], pay_amount, data['payment_type'], data.get('notes',''))); remaining -= pay_amount
        conn.commit(); conn.close()
        log_action('accept_payment', f'Принята оплата {data["amount"]} от {data["patient_id"]}')
        return jsonify({'success': True, 'message': f'Оплата {data["amount"]:,} сум принята'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API РАСПИСАНИЕ ==========
@app.route('/api/appointments')
@login_required
@permission_required('can_schedule_view')
def api_get_appointments():
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM doctors WHERE is_active = 1 ORDER BY full_name'); doctors = [dict(row) for row in cursor.fetchall()]
    cursor.execute('''SELECT a.*, p.full_name as patient_name FROM appointments a JOIN patients p ON a.patient_id = p.id WHERE a.appointment_date = ? ORDER BY a.start_time''', (date,))
    appointments = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'doctors': doctors, 'appointments': appointments})

@app.route('/api/appointments/<int:aid>')
@login_required
def api_get_appointment(aid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT a.*, p.full_name as patient_name FROM appointments a JOIN patients p ON a.patient_id = p.id WHERE a.id = ?', (aid,))
    app = cursor.fetchone(); conn.close()
    if app: return jsonify({'success': True, 'appointment': dict(app)})
    return jsonify({'success': False})

@app.route('/api/appointments/add', methods=['POST'])
@login_required
@permission_required('can_schedule_edit')
def api_add_appointment():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        st = data['start_time']; d = int(data.get('duration', 30)); h, m = map(int, st.split(':')); tm = h*60+m+d; et = f'{tm//60:02d}:{tm%60:02d}'
        cursor.execute('''INSERT INTO appointments (patient_id, doctor_id, appointment_date, start_time, end_time, duration, type, reason, status) VALUES (?,?,?,?,?,?,?,?,?)''',
                     (data['patient_id'], data['doctor_id'], data['appointment_date'], st, et, d, data.get('type'), data.get('reason'), data.get('status','scheduled')))
        conn.commit(); conn.close()
        log_action('create_appointment', f'Запись: пациент {data["patient_id"]} врач {data["doctor_id"]} дата {data["appointment_date"]}')
        return jsonify({'success': True, 'message': 'Запись создана'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/appointments/<int:aid>/update', methods=['POST'])
@login_required
@permission_required('can_schedule_edit')
def api_update_appointment(aid):
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        st = data['start_time']; d = int(data.get('duration', 30)); h, m = map(int, st.split(':')); tm = h*60+m+d; et = f'{tm//60:02d}:{tm%60:02d}'
        cursor.execute('''UPDATE appointments SET patient_id=?, doctor_id=?, appointment_date=?, start_time=?, end_time=?, duration=?, type=?, reason=?, status=? WHERE id=?''',
                     (data['patient_id'], data['doctor_id'], data['appointment_date'], st, et, d, data.get('type'), data.get('reason'), data.get('status'), aid))
        conn.commit(); conn.close()
        return jsonify({'success': True, 'message': 'Запись обновлена'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API ОРТОПЕДИЯ ==========
@app.route('/api/orthopedics')
@login_required
@permission_required('can_ortho_view')
def api_get_orthopedics():
    conn = get_db(); cursor = conn.cursor()
    if session.get('role') == 'technician':
        cursor.execute('''SELECT o.*, p.full_name as patient_name, d.full_name as doctor_name, t.full_name as technician_name
                        FROM orthopedics o JOIN patients p ON o.patient_id = p.id LEFT JOIN doctors d ON o.doctor_id = d.id 
                        LEFT JOIN technicians t ON o.technician_id = t.id
                        WHERE o.technician_id = (SELECT id FROM technicians WHERE full_name = ?) ORDER BY o.order_date DESC''', (session.get('user_name'),))
    else:
        cursor.execute('''SELECT o.*, p.full_name as patient_name, d.full_name as doctor_name, t.full_name as technician_name
                        FROM orthopedics o JOIN patients p ON o.patient_id = p.id LEFT JOIN doctors d ON o.doctor_id = d.id 
                        LEFT JOIN technicians t ON o.technician_id = t.id ORDER BY o.order_date DESC''')
    orders = []
    for row in cursor.fetchall():
        o = dict(row)
        cursor.execute('''SELECT os.*, s.name as service_name FROM orthopedic_services os JOIN services s ON os.service_id = s.id WHERE os.orthopedic_id = ?''', (o['id'],))
        o['services'] = [dict(s) for s in cursor.fetchall()]
        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE treatment_id = ? AND category = 'ortho'", (o['id'],))
        o['paid'] = cursor.fetchone()[0]; o['debt'] = (o['total'] or 0) - o['paid']
        orders.append(o)
    conn.close()
    return jsonify({'success': True, 'orders': orders})

@app.route('/api/orthopedics/add', methods=['POST'])
@login_required
@permission_required('can_ortho_create')
def api_add_orthopedic():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        services = data.get('services', [])
        total = sum(float(s.get('price', 0)) * int(s.get('quantity', 1)) for s in services)
        payments = data.get('payments', {}); cash = payments.get('cash',0); card = payments.get('card',0); transfer = payments.get('transfer',0)
        cursor.execute('''INSERT INTO orthopedics (patient_id, doctor_id, technician_id, total, status, order_date, due_date, notes) VALUES (?,?,?,?,?,?,?,?)''',
                     (data['patient_id'], data['doctor_id'], data.get('technician_id'), total, data.get('status','pending'), data.get('order_date'), data.get('due_date'), data.get('notes')))
        oid = cursor.lastrowid
        for s in services:
            s_total = float(s.get('price', 0)) * int(s.get('quantity', 1))
            cursor.execute('''INSERT INTO orthopedic_services (orthopedic_id, service_id, tooth_number, quantity, price, technician_price, total) VALUES (?,?,?,?,?,?,?)''',
                         (oid, s['service_id'], s.get('tooth_number',''), s.get('quantity',1), s.get('price',0), s.get('technician_price',0), s_total))
        if cash > 0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'cash','ortho')", (data['patient_id'], oid, cash))
        if card > 0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'card','ortho')", (data['patient_id'], oid, card))
        if transfer > 0: cursor.execute("INSERT INTO patient_payments (patient_id, treatment_id, amount, payment_type, category) VALUES (?,?,?,'transfer','ortho')", (data['patient_id'], oid, transfer))
        conn.commit(); conn.close()
        log_action('create_ortho', f'Ортопедический заказ ID:{oid} пациент {data["patient_id"]} сумма {total}')
        return jsonify({'success': True, 'orthopedic_id': oid, 'message': 'Заказ создан'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/orthopedics/<int:oid>/status', methods=['POST'])
@login_required
def api_update_orthopedic_status(oid):
    try:
        data = request.json; new_status = data['status']; conn = get_db(); cursor = conn.cursor()
        cursor.execute('SELECT * FROM orthopedics WHERE id = ?', (oid,)); order = cursor.fetchone()
        if not order: conn.close(); return jsonify({'success': False, 'message': 'Заказ не найден'})
        if new_status == 'closed':
            if not has_permission('can_ortho_close'): conn.close(); return jsonify({'success': False, 'message': 'Нет прав'})
            cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE treatment_id = ? AND category = 'ortho'", (oid,)); paid = cursor.fetchone()[0]; debt = (order['total'] or 0) - paid
            if debt > 0: conn.close(); return jsonify({'success': False, 'message': f'Долг: {debt:,} сум'})
            if order['status'] != 'done': conn.close(); return jsonify({'success': False, 'message': 'Сначала выдайте пациенту'})
            cursor.execute('''UPDATE orthopedics SET status = ?, closed_date = datetime("now","localtime"), closed_by = ? WHERE id = ?''', (new_status, session.get('user_id'), oid))
        elif new_status in ['pending','sent','ready','done']:
            if not has_permission('can_ortho_status'): conn.close(); return jsonify({'success': False, 'message': 'Нет прав'})
            if new_status == 'done': cursor.execute('UPDATE orthopedics SET status = ?, completion_date = datetime("now","localtime") WHERE id = ?', (new_status, oid))
            else: cursor.execute('UPDATE orthopedics SET status = ? WHERE id = ?', (new_status, oid))
        conn.commit(); conn.close()
        log_action('update_ortho_status', f'Статус заказа ID:{oid} изменён на {new_status}')
        return jsonify({'success': True, 'message': 'Статус обновлён'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/orthopedics/<int:oid>/delete', methods=['POST'])
@login_required
def api_delete_orthopedic(oid):
    if session.get('role') != 'admin': return jsonify({'success': False, 'message': 'Только админ может удалять заказы'})
    try:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute('DELETE FROM orthopedic_services WHERE orthopedic_id = ?', (oid,))
        cursor.execute('DELETE FROM orthopedics WHERE id = ?', (oid,))
        cursor.execute("DELETE FROM patient_payments WHERE treatment_id = ? AND category = 'ortho'", (oid,))
        conn.commit(); conn.close()
        log_action('delete_ortho', f'Удалён заказ ID:{oid}')
        return jsonify({'success': True, 'message': 'Заказ удалён'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API ВЫПЛАТЫ ==========
@app.route('/api/doctors/<int:did>/pay', methods=['POST'])
@login_required
@permission_required('can_salary_pay')
def api_pay_doctor(did):
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('''INSERT INTO doctor_earnings (doctor_id, amount, status, paid_date, paid_amount, payment_type) VALUES (?, 0, 'paid', datetime('now','localtime'), ?, ?)''', (did, data['amount'], data.get('payment_type','cash')))
        cursor.execute('SELECT full_name FROM doctors WHERE id = ?', (did,)); dn = cursor.fetchone()[0]
        cursor.execute('''INSERT INTO expenses (expense_date, amount, category, receiver, notes) VALUES (datetime('now','localtime'), ?, 'Зарплата', ?, ?)''', (data['amount'], dn, f'Выплата ЗП врачу {dn}'))
        conn.commit(); conn.close()
        log_action('pay_doctor', f'Выплата врачу {dn}: {data["amount"]} сум')
        return jsonify({'success': True, 'message': f'Выплата врачу {data["amount"]:,} сум'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/technicians/pay', methods=['POST'])
@login_required
@permission_required('can_salary_pay')
def api_pay_technician():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('''INSERT INTO technician_payments (technician_id, orthopedic_id, amount, payment_type) VALUES (?, 0, ?, 'cash')''', (data.get('technician_id'), data['amount']))
        cursor.execute('SELECT full_name FROM technicians WHERE id = ?', (data.get('technician_id'),)); tn = cursor.fetchone()[0]
        cursor.execute('''INSERT INTO expenses (expense_date, amount, category, receiver, notes) VALUES (datetime('now','localtime'), ?, 'Техник', ?, ?)''', (data['amount'], tn, f'Выплата технику {tn}'))
        conn.commit(); conn.close()
        log_action('pay_technician', f'Выплата технику {tn}: {data["amount"]} сум')
        return jsonify({'success': True, 'message': f'Оплата технику {data["amount"]:,} сум'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

# ========== API ФИНАНСЫ ==========
@app.route('/api/finance/stats')
@login_required
@permission_required('can_finance_view')
def api_finance_stats():
    conn = get_db(); cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d'); ms = datetime.now().strftime('%Y-%m-01')
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE date(payment_date) >= ?", (ms,)); income = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE date(expense_date) >= ?", (ms,)); expenses = cursor.fetchone()[0]
    cursor.execute('''SELECT d.full_name, COALESCE(SUM(pp.amount), 0) as total FROM doctors d LEFT JOIN treatments t ON d.id = t.doctor_id LEFT JOIN patient_payments pp ON t.id = pp.treatment_id AND date(pp.payment_date) = ? WHERE d.is_active = 1 GROUP BY d.id ORDER BY total DESC''', (today,))
    doctor_income = [dict(row) for row in cursor.fetchall()]
    cursor.execute('''SELECT date(pp.payment_date) as date, COALESCE(SUM(pp.amount), 0) as total, COALESCE(SUM(CASE WHEN pp.payment_type='cash' THEN pp.amount ELSE 0 END), 0) as cash, COALESCE(SUM(CASE WHEN pp.payment_type='card' THEN pp.amount ELSE 0 END), 0) as card, COALESCE(SUM(CASE WHEN pp.payment_type='transfer' THEN pp.amount ELSE 0 END), 0) as transfer FROM patient_payments pp WHERE date(pp.payment_date) >= ? GROUP BY date(pp.payment_date) ORDER BY date DESC LIMIT 30''', (ms,))
    daily = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'income': income, 'expenses': expenses, 'balance': income - expenses, 'doctor_income': doctor_income, 'daily': daily})

@app.route('/api/finance/income')
@login_required
@permission_required('can_finance_view')
def api_finance_income():
    date_from = request.args.get('date_from', '2000-01-01'); date_to = request.args.get('date_to', '2100-12-31'); doctor_id = request.args.get('doctor_id', 'all')
    conn = get_db(); cursor = conn.cursor()
    doc_filter = '' if doctor_id == 'all' else f' AND t.doctor_id = {doctor_id}'
    cursor.execute(f'''SELECT d.full_name, COALESCE(SUM(CASE WHEN pp.category = 'treatment' THEN pp.amount ELSE 0 END), 0) as treatment, COALESCE(SUM(pp.amount), 0) as total FROM doctors d LEFT JOIN treatments t ON d.id = t.doctor_id LEFT JOIN patient_payments pp ON t.id = pp.treatment_id AND date(pp.payment_date) BETWEEN ? AND ? WHERE d.is_active = 1 {doc_filter} GROUP BY d.id''', (date_from, date_to))
    doctor_income = {r['full_name']: {'treatment': r['treatment'] or 0, 'ortho': 0, 'total': r['total'] or 0} for r in cursor.fetchall()}
    doc_filter_o = '' if doctor_id == 'all' else f' AND o.doctor_id = {doctor_id}'
    cursor.execute(f'''SELECT d.full_name, COALESCE(SUM(CASE WHEN pp.category = 'ortho' THEN pp.amount ELSE 0 END), 0) as ortho FROM doctors d LEFT JOIN orthopedics o ON d.id = o.doctor_id LEFT JOIN patient_payments pp ON o.id = pp.treatment_id AND date(pp.payment_date) BETWEEN ? AND ? WHERE d.is_active = 1 {doc_filter_o} GROUP BY d.id''', (date_from, date_to))
    for r in cursor.fetchall():
        name = r['full_name']
        if name in doctor_income: doctor_income[name]['ortho'] = r['ortho'] or 0; doctor_income[name]['total'] += r['ortho'] or 0
        else: doctor_income[name] = {'treatment': 0, 'ortho': r['ortho'] or 0, 'total': r['ortho'] or 0}
    result = [{'full_name': k, **v} for k, v in doctor_income.items()]; result.sort(key=lambda x: x['total'], reverse=True)
    cursor.execute(f'''SELECT date(pp.payment_date) as date, COALESCE(SUM(CASE WHEN pp.payment_type='cash' THEN pp.amount ELSE 0 END), 0) as cash, COALESCE(SUM(CASE WHEN pp.payment_type='card' THEN pp.amount ELSE 0 END), 0) as card, COALESCE(SUM(CASE WHEN pp.payment_type='transfer' THEN pp.amount ELSE 0 END), 0) as transfer, COALESCE(SUM(pp.amount), 0) as total FROM patient_payments pp WHERE date(pp.payment_date) BETWEEN ? AND ? GROUP BY date(pp.payment_date) ORDER BY date DESC''', (date_from, date_to))
    daily = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'doctor_income': result, 'daily': daily})

@app.route('/api/expenses/add', methods=['POST'])
@login_required
@permission_required('can_finance_edit')
def api_add_expense():
    try:
        data = request.json; conn = get_db(); cursor = conn.cursor()
        cursor.execute('INSERT INTO expenses (expense_date, amount, category, receiver, notes) VALUES (?,?,?,?,?)', (data.get('expense_date'), data.get('amount'), data.get('category'), data.get('receiver'), data.get('notes')))
        conn.commit(); conn.close()
        log_action('add_expense', f'Расход {data.get("amount")} сум: {data.get("category")}')
        return jsonify({'success': True, 'message': 'Расход добавлен'})
    except Exception as e: return jsonify({'success': False, 'message': str(e)})

@app.route('/api/expenses')
@login_required
@permission_required('can_finance_view')
def api_get_expenses():
    df = request.args.get('from', '2000-01-01'); dt = request.args.get('to', '2100-12-31')
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses WHERE date(expense_date) BETWEEN ? AND ? ORDER BY expense_date DESC', (df, dt))
    expenses = [dict(row) for row in cursor.fetchall()]; conn.close()
    return jsonify({'success': True, 'expenses': expenses})

# ========== API ОТЧЁТЫ ==========
@app.route('/api/reports/salary')
@login_required
@permission_required('can_reports_view')
def api_reports_salary():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('''SELECT d.id, d.full_name, d.therapy_percent, d.surgery_percent, d.ortho_percent, COALESCE(SUM(CASE WHEN s.category='therapy' THEN ts.total ELSE 0 END), 0) as therapy_sum, COALESCE(SUM(CASE WHEN s.category='surgery' THEN ts.total ELSE 0 END), 0) as surgery_sum, COALESCE(SUM(CASE WHEN s.category='orthopedics' THEN ts.total ELSE 0 END), 0) as ortho_sum FROM doctors d LEFT JOIN treatments t ON d.id = t.doctor_id LEFT JOIN treatment_services ts ON t.id = ts.treatment_id LEFT JOIN services s ON ts.service_id = s.id GROUP BY d.id''')
    doctor_salary = []
    for row in cursor.fetchall():
        r = dict(row)
        cursor.execute('SELECT COALESCE(SUM(os.total), 0) FROM orthopedic_services os JOIN orthopedics o ON os.orthopedic_id = o.id WHERE o.doctor_id = ? AND o.status = "closed"', (r['id'],))
        r['ortho_sum'] += cursor.fetchone()[0]
        r['total_salary'] = (r['therapy_sum']*(r['therapy_percent'] or 0) + r['surgery_sum']*(r['surgery_percent'] or 0) + r['ortho_sum']*(r['ortho_percent'] or 0)) / 100
        cursor.execute('SELECT COALESCE(SUM(paid_amount), 0) FROM doctor_earnings WHERE doctor_id = ? AND status = "paid"', (r['id'],)); r['paid'] = cursor.fetchone()[0]; r['debt'] = r['total_salary'] - r['paid']
        doctor_salary.append(r)
    cursor.execute('''SELECT t.id, t.full_name, COALESCE(SUM(os.technician_price * os.quantity), 0) as total FROM technicians t LEFT JOIN orthopedics o ON t.id = o.technician_id AND o.status = 'closed' LEFT JOIN orthopedic_services os ON os.orthopedic_id = o.id GROUP BY t.id''')
    technician_salary = []
    for row in cursor.fetchall():
        r = dict(row)
        cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM technician_payments WHERE technician_id = ?', (r['id'],)); r['paid'] = cursor.fetchone()[0]; r['debt'] = (r['total'] or 0) - r['paid']
        technician_salary.append(r)
    conn.close()
    return jsonify({'success': True, 'doctor_salary': doctor_salary, 'technician_salary': technician_salary})

@app.route('/api/reports/full')
@login_required
@permission_required('can_reports_view')
def api_reports_full():
    df = request.args.get('date_from', '2000-01-01'); dt = request.args.get('date_to', '2100-12-31'); did = request.args.get('doctor_id', 'all')
    conn = get_db(); cursor = conn.cursor()
    docf = '' if did == 'all' else f' AND t.doctor_id = {did}'; docfp = '' if did == 'all' else f' AND pp.treatment_id IN (SELECT id FROM treatments WHERE doctor_id = {did})'; docfo = '' if did == 'all' else f' AND o.doctor_id = {did}'
    
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE date(payment_date) BETWEEN ? AND ?", (df, dt)); total_revenue = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT patient_id) FROM patient_payments WHERE date(payment_date) BETWEEN ? AND ?", (df, dt)); patients_count = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE payment_type='cash' AND date(payment_date) BETWEEN ? AND ?", (df, dt)); cash = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE payment_type='card' AND date(payment_date) BETWEEN ? AND ?", (df, dt)); card = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM patient_payments WHERE payment_type='transfer' AND date(payment_date) BETWEEN ? AND ?", (df, dt)); transfer = cursor.fetchone()[0]
    cursor.execute(f"SELECT COALESCE(SUM(debt), 0) FROM treatments WHERE debt > 0 AND date(treatment_date) BETWEEN ? AND ? {docf}", (df, dt)); treatment_debt = cursor.fetchone()[0] or 0
    cursor.execute(f"""SELECT COALESCE(SUM(o.total - COALESCE((SELECT SUM(pp2.amount) FROM patient_payments pp2 WHERE pp2.treatment_id = o.id AND pp2.category='ortho'), 0)), 0) FROM orthopedics o WHERE date(o.order_date) BETWEEN ? AND ? {docfo}""", (df, dt)); ortho_debt = cursor.fetchone()[0] or 0
    if ortho_debt < 0: ortho_debt = 0
    summary = {'total_revenue': total_revenue, 'patients_count': patients_count, 'cash': cash, 'card': card, 'transfer': transfer, 'total_debt': treatment_debt + ortho_debt}
    
    cursor.execute(f'''SELECT date(pp.payment_date) as date, COUNT(DISTINCT pp.patient_id) as patients, COALESCE(SUM(CASE WHEN pp.payment_type='cash' THEN pp.amount ELSE 0 END), 0) as cash, COALESCE(SUM(CASE WHEN pp.payment_type='card' THEN pp.amount ELSE 0 END), 0) as card, COALESCE(SUM(CASE WHEN pp.payment_type='transfer' THEN pp.amount ELSE 0 END), 0) as transfer, COALESCE(SUM(pp.amount), 0) as total FROM patient_payments pp WHERE date(pp.payment_date) BETWEEN ? AND ?{docfp} GROUP BY date(pp.payment_date) ORDER BY date(pp.payment_date)''', (df, dt))
    daily = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute(f'''SELECT d.full_name, COALESCE(t_data.patients,0)+COALESCE(o_data.patients,0) as patients, COALESCE(t_data.total,0)+COALESCE(o_data.total,0) as total, COALESCE(t_data.paid,0)+COALESCE(o_data.paid,0) as paid, COALESCE(t_data.debt,0)+COALESCE(o_data.debt,0) as debt FROM doctors d LEFT JOIN (SELECT t.doctor_id, COUNT(DISTINCT t.patient_id) as patients, COALESCE(SUM(t.total),0) as total, COALESCE(SUM(t.paid),0) as paid, COALESCE(SUM(t.debt),0) as debt FROM treatments t WHERE date(t.treatment_date) BETWEEN ? AND ? {'' if did=='all' else f' AND t.doctor_id={did}'} GROUP BY t.doctor_id) t_data ON d.id=t_data.doctor_id LEFT JOIN (SELECT o.doctor_id, COUNT(DISTINCT o.patient_id) as patients, COALESCE(SUM(o.total),0) as total, COALESCE(SUM((SELECT COALESCE(SUM(pp.amount),0) FROM patient_payments pp WHERE pp.treatment_id=o.id AND pp.category='ortho')),0) as paid, COALESCE(SUM(o.total-(SELECT COALESCE(SUM(pp.amount),0) FROM patient_payments pp WHERE pp.treatment_id=o.id AND pp.category='ortho')),0) as debt FROM orthopedics o WHERE date(o.order_date) BETWEEN ? AND ? {'' if did=='all' else f' AND o.doctor_id={did}'} GROUP BY o.doctor_id) o_data ON d.id=o_data.doctor_id WHERE d.is_active=1 ORDER BY total DESC''', (df, dt, df, dt))
    doctors = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute(f'''SELECT d.full_name as doctor_name, p.full_name as patient_name, s.name as service_name, ts.tooth_number, ts.quantity, ts.price, ts.total, t.treatment_date, 'treatment' as source FROM treatments t JOIN doctors d ON t.doctor_id=d.id JOIN patients p ON t.patient_id=p.id JOIN treatment_services ts ON t.id=ts.treatment_id JOIN services s ON ts.service_id=s.id WHERE date(t.treatment_date) BETWEEN ? AND ? {'' if did=='all' else f' AND t.doctor_id={did}'}''', (df, dt))
    treatment_details = [dict(row) for row in cursor.fetchall()]
    cursor.execute(f'''SELECT d.full_name as doctor_name, p.full_name as patient_name, s.name as service_name, os.tooth_number, os.quantity, os.price, os.total, o.order_date as treatment_date, 'ortho' as source FROM orthopedics o JOIN doctors d ON o.doctor_id=d.id JOIN patients p ON o.patient_id=p.id JOIN orthopedic_services os ON os.orthopedic_id=o.id JOIN services s ON os.service_id=s.id WHERE date(o.order_date) BETWEEN ? AND ? {'' if did=='all' else f' AND o.doctor_id={did}'}''', (df, dt))
    ortho_details = [dict(row) for row in cursor.fetchall()]
    doctor_details = treatment_details + ortho_details; doctor_details.sort(key=lambda x: x['treatment_date'] or '', reverse=True)
    
    cursor.execute(f'''SELECT s.name, s.category, COALESCE(ts_data.count,0)+COALESCE(o_data.count,0) as count, COALESCE(ts_data.total,0)+COALESCE(o_data.total,0) as total FROM services s LEFT JOIN (SELECT ts.service_id, COUNT(ts.id) as count, COALESCE(SUM(ts.total),0) as total FROM treatment_services ts JOIN treatments t ON ts.treatment_id=t.id AND date(t.treatment_date) BETWEEN ? AND ? GROUP BY ts.service_id) ts_data ON s.id=ts_data.service_id LEFT JOIN (SELECT os.service_id, COUNT(os.id) as count, COALESCE(SUM(os.total),0) as total FROM orthopedic_services os JOIN orthopedics o ON os.orthopedic_id=o.id WHERE date(o.order_date) BETWEEN ? AND ? GROUP BY os.service_id) o_data ON s.id=o_data.service_id WHERE s.is_active=1 ORDER BY total DESC''', (df, dt, df, dt))
    services = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute('''SELECT p.id, p.full_name, p.phone, COALESCE(t_debt.total_debt,0)+COALESCE(o_debt.ortho_debt,0) as debt FROM patients p LEFT JOIN (SELECT patient_id, SUM(debt) as total_debt FROM treatments WHERE debt>0 GROUP BY patient_id) t_debt ON p.id=t_debt.patient_id LEFT JOIN (SELECT o.patient_id, SUM(o.total)-COALESCE(SUM(payments.paid),0) as ortho_debt FROM orthopedics o LEFT JOIN (SELECT treatment_id, SUM(amount) as paid FROM patient_payments WHERE category='ortho' GROUP BY treatment_id) payments ON o.id=payments.treatment_id GROUP BY o.patient_id) o_debt ON p.id=o_debt.patient_id WHERE COALESCE(t_debt.total_debt,0)+COALESCE(o_debt.ortho_debt,0)>0 ORDER BY debt DESC LIMIT 50''')
    debtors = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute('''SELECT de.*, d.full_name FROM doctor_earnings de JOIN doctors d ON de.doctor_id=d.id WHERE date(de.paid_date) BETWEEN ? AND ? ORDER BY de.paid_date DESC''', (df, dt))
    doctor_payments = [dict(row) for row in cursor.fetchall()]
    cursor.execute('''SELECT tp.*, t.full_name FROM technician_payments tp JOIN technicians t ON tp.technician_id=t.id WHERE date(tp.paid_date) BETWEEN ? AND ? ORDER BY tp.paid_date DESC''', (df, dt))
    technician_payments = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute('''SELECT d.id, d.full_name, d.therapy_percent, d.surgery_percent, d.ortho_percent, COALESCE(SUM(CASE WHEN s.category='therapy' THEN ts.total ELSE 0 END),0) as therapy_sum, COALESCE(SUM(CASE WHEN s.category='surgery' THEN ts.total ELSE 0 END),0) as surgery_sum, COALESCE(SUM(CASE WHEN s.category='orthopedics' THEN ts.total ELSE 0 END),0) as ortho_sum FROM doctors d LEFT JOIN treatments t ON d.id=t.doctor_id LEFT JOIN treatment_services ts ON t.id=ts.treatment_id LEFT JOIN services s ON ts.service_id=s.id GROUP BY d.id''')
    salary = []
    for row in cursor.fetchall():
        r = dict(row)
        cursor.execute('SELECT COALESCE(SUM(os.total),0) FROM orthopedic_services os JOIN orthopedics o ON os.orthopedic_id=o.id WHERE o.doctor_id=? AND o.status="closed"', (r['id'],)); r['ortho_sum'] += cursor.fetchone()[0]
        r['total_salary'] = (r['therapy_sum']*(r['therapy_percent'] or 0) + r['surgery_sum']*(r['surgery_percent'] or 0) + r['ortho_sum']*(r['ortho_percent'] or 0)) / 100
        cursor.execute('SELECT COALESCE(SUM(paid_amount),0) FROM doctor_earnings WHERE doctor_id=? AND status="paid"', (r['id'],)); r['paid'] = cursor.fetchone()[0]; r['debt'] = r['total_salary'] - r['paid']
        salary.append(r)
    
    cursor.execute('''SELECT t.id, t.full_name, COALESCE(SUM(os.technician_price*os.quantity),0) as total FROM technicians t LEFT JOIN orthopedics o ON t.id=o.technician_id AND o.status='closed' LEFT JOIN orthopedic_services os ON os.orthopedic_id=o.id GROUP BY t.id''')
    technician_salary = []
    for row in cursor.fetchall():
        r = dict(row)
        cursor.execute('SELECT COALESCE(SUM(amount),0) FROM technician_payments WHERE technician_id=?', (r['id'],)); r['paid'] = cursor.fetchone()[0]; r['debt'] = (r['total'] or 0) - r['paid']
        technician_salary.append(r)
    
    conn.close()
    return jsonify({'success': True, 'summary': summary, 'daily': daily, 'doctors': doctors, 'services': services, 'debtors': debtors, 'doctor_payments': doctor_payments, 'technician_payments': technician_payments, 'salary': salary, 'technician_salary': technician_salary, 'doctor_details': doctor_details})

# ========== API ПРОДВИНУТЫЙ ОТЧЁТ ==========
@app.route('/api/reports/advanced')
@login_required
@permission_required('can_reports_view')
def api_reports_advanced():
    df = request.args.get('date_from', '2000-01-01'); dt = request.args.get('date_to', '2100-12-31')
    did = request.args.get('doctor_id', 'all'); tid = request.args.get('technician_id', 'all')
    rtype = request.args.get('type', 'all'); status = request.args.get('status', 'all')
    min_amount = request.args.get('min_amount', '0')
    
    conn = get_db(); cursor = conn.cursor()
    doc_filter = '' if did == 'all' else f' AND t.doctor_id = {did}'
    doc_filter_o = '' if did == 'all' else f' AND o.doctor_id = {did}'
    tech_filter = '' if tid == 'all' else f' AND o.technician_id = {tid}'
    status_filter = '' if status == 'all' else f" AND o.status = '{status}'"
    min_filter = '' if min_amount == '0' else f' AND o.total >= {min_amount}'
    
    cursor.execute(f'''SELECT COALESCE(SUM(CASE WHEN s.category='therapy' THEN ts.total ELSE 0 END),0) as therapy_sum, COALESCE(SUM(CASE WHEN s.category='surgery' THEN ts.total ELSE 0 END),0) as surgery_sum, COUNT(CASE WHEN s.category='therapy' THEN 1 END) as therapy_count, COUNT(CASE WHEN s.category='surgery' THEN 1 END) as surgery_count FROM treatments t JOIN treatment_services ts ON t.id=ts.treatment_id JOIN services s ON ts.service_id=s.id WHERE date(t.treatment_date) BETWEEN ? AND ? {doc_filter}''', (df, dt))
    t_data = dict(cursor.fetchone())
    cursor.execute(f'''SELECT COALESCE(SUM(os.total),0) as ortho_sum, COUNT(os.id) as ortho_count FROM orthopedic_services os JOIN orthopedics o ON os.orthopedic_id=o.id WHERE date(o.order_date) BETWEEN ? AND ? {doc_filter_o} {tech_filter} {status_filter} {min_filter}''', (df, dt))
    o_data = dict(cursor.fetchone())
    summary_cat = {'therapy_sum': t_data['therapy_sum'] or 0, 'therapy_count': t_data['therapy_count'] or 0, 'surgery_sum': t_data['surgery_sum'] or 0, 'surgery_count': t_data['surgery_count'] or 0, 'ortho_sum': o_data['ortho_sum'] or 0, 'ortho_count': o_data['ortho_count'] or 0}
    
    cursor.execute(f'''SELECT d.full_name, COALESCE(SUM(CASE WHEN s.category='therapy' THEN ts.total ELSE 0 END),0) as therapy_sum, COALESCE(SUM(CASE WHEN s.category='surgery' THEN ts.total ELSE 0 END),0) as surgery_sum FROM doctors d LEFT JOIN treatments t ON d.id=t.doctor_id AND date(t.treatment_date) BETWEEN ? AND ? {'' if did=='all' else f' AND d.id={did}'} LEFT JOIN treatment_services ts ON t.id=ts.treatment_id LEFT JOIN services s ON ts.service_id=s.id WHERE d.is_active=1 GROUP BY d.id''', (df, dt))
    doctor_data = {r['full_name']: dict(r) for r in cursor.fetchall()}
    cursor.execute(f'''SELECT d.full_name, COALESCE(SUM(os.total),0) as ortho_sum, COUNT(DISTINCT o.id) as ortho_orders FROM doctors d LEFT JOIN orthopedics o ON d.id=o.doctor_id AND date(o.order_date) BETWEEN ? AND ? {'' if did=='all' else f' AND d.id={did}'} LEFT JOIN orthopedic_services os ON os.orthopedic_id=o.id WHERE d.is_active=1 GROUP BY d.id''', (df, dt))
    for r in cursor.fetchall():
        name = r['full_name']
        if name in doctor_data: doctor_data[name]['ortho_sum'] = r['ortho_sum'] or 0; doctor_data[name]['ortho_orders'] = r['ortho_orders'] or 0
        else: doctor_data[name] = dict(r)
    doctors_adv = []
    for name, d in doctor_data.items():
        doctors_adv.append({'full_name': name, 'therapy_sum': d.get('therapy_sum',0) or 0, 'surgery_sum': d.get('surgery_sum',0) or 0, 'ortho_sum': d.get('ortho_sum',0) or 0, 'ortho_orders': d.get('ortho_orders',0) or 0, 'total': (d.get('therapy_sum',0) or 0) + (d.get('surgery_sum',0) or 0) + (d.get('ortho_sum',0) or 0)})
    doctors_adv.sort(key=lambda x: x['total'], reverse=True)
    
    cursor.execute(f'''SELECT t.full_name, COUNT(DISTINCT o.id) as orders, COUNT(os.id) as services, COALESCE(SUM(os.technician_price*os.quantity),0) as total FROM technicians t LEFT JOIN orthopedics o ON t.id=o.technician_id AND date(o.order_date) BETWEEN ? AND ? {tech_filter} LEFT JOIN orthopedic_services os ON os.orthopedic_id=o.id WHERE t.is_active=1 GROUP BY t.id ORDER BY total DESC''', (df, dt))
    technicians_adv = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute(f'''SELECT s.name, s.category, COUNT(ts.id) as count, COALESCE(SUM(ts.total),0) as total FROM services s LEFT JOIN treatment_services ts ON s.id=ts.service_id JOIN treatments t ON ts.treatment_id=t.id AND date(t.treatment_date) BETWEEN ? AND ? {doc_filter} WHERE s.is_active=1 AND s.category!='orthopedics' GROUP BY s.id''', (df, dt))
    services_t = [dict(row) for row in cursor.fetchall()]
    cursor.execute(f'''SELECT s.name, s.category, COUNT(os.id) as count, COALESCE(SUM(os.total),0) as total FROM services s LEFT JOIN orthopedic_services os ON s.id=os.service_id JOIN orthopedics o ON os.orthopedic_id=o.id AND date(o.order_date) BETWEEN ? AND ? {doc_filter_o} {tech_filter} {status_filter} {min_filter} WHERE s.is_active=1 AND s.category='orthopedics' GROUP BY s.id''', (df, dt))
    services_o = [dict(row) for row in cursor.fetchall()]
    services_adv = services_t + services_o; services_adv.sort(key=lambda x: x['total'] or 0, reverse=True)
    
    details = []
    if rtype != 'ortho':
        cursor.execute(f'''SELECT d.full_name as doctor_name, p.full_name as patient_name, p.phone as patient_phone, p.id as patient_id, s.name as service_name, s.category as service_category, ts.tooth_number, ts.quantity, ts.price, ts.total, t.treatment_date, 'Лечение' as type, t.status, t.diagnosis, t.notes, t.paid, t.debt, NULL as technician_price, NULL as technician_name, NULL as due_date, NULL as completion_date, NULL as closed_date FROM treatments t JOIN doctors d ON t.doctor_id=d.id JOIN patients p ON t.patient_id=p.id JOIN treatment_services ts ON t.id=ts.treatment_id JOIN services s ON ts.service_id=s.id WHERE date(t.treatment_date) BETWEEN ? AND ? {doc_filter} ORDER BY t.treatment_date DESC LIMIT 1000''', (df, dt))
        details += [dict(row) for row in cursor.fetchall()]
    if rtype != 'treatment':
        cursor.execute(f'''SELECT d.full_name as doctor_name, p.full_name as patient_name, p.phone as patient_phone, p.id as patient_id, s.name as service_name, s.category as service_category, os.tooth_number, os.quantity, os.price, os.technician_price, os.total, o.order_date as treatment_date, 'Ортопедия' as type, o.status, NULL as diagnosis, o.notes, COALESCE((SELECT SUM(pp.amount) FROM patient_payments pp WHERE pp.treatment_id = o.id AND pp.category='ortho'), 0) as paid, o.total - COALESCE((SELECT SUM(pp.amount) FROM patient_payments pp WHERE pp.treatment_id = o.id AND pp.category='ortho'), 0) as debt, tech.full_name as technician_name, o.due_date, o.completion_date, o.closed_date FROM orthopedics o JOIN doctors d ON o.doctor_id=d.id JOIN patients p ON o.patient_id=p.id JOIN orthopedic_services os ON os.orthopedic_id=o.id JOIN services s ON os.service_id=s.id LEFT JOIN technicians tech ON o.technician_id=tech.id WHERE date(o.order_date) BETWEEN ? AND ? {doc_filter_o} {tech_filter} {status_filter} {min_filter} ORDER BY o.order_date DESC LIMIT 1000''', (df, dt))
        details += [dict(row) for row in cursor.fetchall()]
    details.sort(key=lambda x: x['treatment_date'] or '', reverse=True)
    
    conn.close()
    return jsonify({'success': True, 'summary_cat': summary_cat, 'doctors': doctors_adv, 'technicians': technicians_adv, 'services': services_adv, 'details': details})

# ========== API ЖУРНАЛ ==========
@app.route('/api/reports/logs')
@login_required
@permission_required('can_reports_view')
def api_reports_logs():
    df = request.args.get('date_from', '2000-01-01'); dt = request.args.get('date_to', '2100-12-31')
    uid = request.args.get('user_id', 'all'); act = request.args.get('action', 'all')
    conn = get_db(); cursor = conn.cursor()
    user_filter = '' if uid == 'all' else f' AND ul.user_id = {uid}'
    action_filter = '' if act == 'all' else f" AND ul.action = '{act}'"
    cursor.execute(f'''SELECT ul.*, u.full_name as user_name FROM user_logs ul LEFT JOIN users u ON ul.user_id = u.id WHERE date(ul.created_at) BETWEEN ? AND ? {user_filter} {action_filter} ORDER BY ul.created_at DESC LIMIT 500''', (df, dt))
    logs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'logs': logs})

# ========== ПЕЧАТНЫЕ ФОРМЫ ==========
@app.route('/print/contract/<patient_id>')
@login_required
@permission_required('can_print')
def print_contract(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,)); patient = cursor.fetchone(); conn.close()
    if not patient: return 'Пациент не найден', 404
    return render_template('print_contract.html', patient=dict(patient), clinic_name=get_setting('clinic_name') or 'STOMALUX', today=datetime.now().strftime('%d.%m.%Y'))

@app.route('/print/consent/<patient_id>')
@login_required
@permission_required('can_print')
def print_consent(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,)); patient = cursor.fetchone(); conn.close()
    if not patient: return 'Пациент не найден', 404
    return render_template('print_consent.html', patient=dict(patient), today=datetime.now().strftime('%d.%m.%Y'))

@app.route('/print/anamnesis/<patient_id>')
@login_required
@permission_required('can_print')
def print_anamnesis(patient_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,)); patient = cursor.fetchone()
    cursor.execute("SELECT * FROM anamnesis_questions WHERE is_active=1 ORDER BY order_num"); questions = [dict(row) for row in cursor.fetchall()]
    conn.close()
    if not patient: return 'Пациент не найден', 404
    return render_template('print_anamnesis.html', patient=dict(patient), questions=questions, today=datetime.now().strftime('%d.%m.%Y'))

@app.route('/print/check/<payment_id>')
@login_required
@permission_required('can_print')
def print_check(payment_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('''SELECT pp.*, p.full_name as patient_name, p.id as patient_id FROM patient_payments pp JOIN patients p ON pp.patient_id = p.id WHERE pp.id = ?''', (payment_id,))
    payment = cursor.fetchone(); conn.close()
    if not payment: return 'Платёж не найден', 404
    return render_template('print_check.html', payment=dict(payment), clinic_name=get_setting('clinic_name') or 'STOMALUX', get_setting=get_setting)

@app.route('/print/prescription/<int:note_id>')
@login_required
@permission_required('can_print')
def print_prescription(note_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute('''SELECT pn.*, p.full_name as patient_name, p.birth_date, u.full_name as doctor_name 
                    FROM patient_notes pn JOIN patients p ON pn.patient_id = p.id 
                    LEFT JOIN users u ON pn.user_id = u.id WHERE pn.id = ?''', (note_id,))
    note = cursor.fetchone(); conn.close()
    if not note: return 'Рецепт не найден', 404
    return render_template('print_prescription.html', note=dict(note), 
                          clinic_name=get_setting('clinic_name') or 'STOMALUX',
                          clinic_phone=get_setting('clinic_phone'),
                          clinic_address=get_setting('clinic_address'))

# ========== ЗАПУСК ==========
if __name__ == '__main__':
    print('=' * 50)
    print('🦷 STOMALUX')
    print('=' * 50)
    print('🚀 http://localhost:5000')
    print('👑 admin / 123')
    print('⚠️ Добавьте врачей и техников в Настройках')
    print('=' * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)