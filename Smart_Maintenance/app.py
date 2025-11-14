from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from datetime import datetime, timedelta
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
try:
    import qrcode
    import io
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False
    import io

app = Flask(__name__)
app.secret_key = 'smart_maintenance_secret_key_2024'
app.config['DATABASE'] = 'maintenance.db'

# Template filters for Turkish display
@app.template_filter('status_tr')
def status_tr_filter(status):
    status_map = {
        'aktif': 'Aktif',
        'beklemede': 'Beklemede',
        'arizali': 'Arızalı',
        'devam_ediyor': 'Devam Ediyor',
        'tamamlandi': 'Tamamlandı'
    }
    return status_map.get(status, status)

@app.template_filter('type_tr')
def type_tr_filter(type):
    type_map = {
        'bakim': 'Bakım',
        'ariza': 'Arıza'
    }
    return type_map.get(type, type)

@app.template_filter('priority_tr')
def priority_tr_filter(priority):
    priority_map = {
        'yuksek': 'Yüksek',
        'normal': 'Normal',
        'dusuk': 'Düşük'
    }
    return priority_map.get(priority, priority)

@app.template_filter('date_format')
def date_format_filter(date_str):
    """Tarih string'ini formatla"""
    if not date_str:
        return '-'
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        return date_obj.strftime('%d.%m.%Y')
    except:
        return date_str

# Veritabanı bağlantısı
def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

# Veritabanı başlatma
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Kullanıcılar tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            factory_id INTEGER,
            name TEXT NOT NULL,
            FOREIGN KEY (factory_id) REFERENCES factories(id)
        )
    ''')
    
    # Fabrikalar tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS factories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Makineler tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS machines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            factory_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            model_number TEXT,
            serial_number TEXT,
            status TEXT DEFAULT 'aktif',
            maintenance_interval_days INTEGER DEFAULT 30,
            last_maintenance_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (factory_id) REFERENCES factories(id)
        )
    ''')
    
    # Bakım kayıtları tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id INTEGER NOT NULL,
            factory_id INTEGER NOT NULL,
            technician_id INTEGER,
            type TEXT NOT NULL,
            description TEXT,
            priority TEXT DEFAULT 'normal',
            status TEXT DEFAULT 'beklemede',
            reported_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_date TIMESTAMP,
            FOREIGN KEY (machine_id) REFERENCES machines(id),
            FOREIGN KEY (factory_id) REFERENCES factories(id),
            FOREIGN KEY (technician_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Örnek verileri ekle
def insert_sample_data():
    conn = get_db()
    cursor = conn.cursor()
    
    # Örnek fabrikalar
    factories = [
        ('ABC Metal', 'İstanbul, Türkiye', '0212-555-0101'),
        ('Delta Gıda', 'Ankara, Türkiye', '0312-555-0202'),
        ('Nova Tekstil', 'İzmir, Türkiye', '0232-555-0303')
    ]
    
    factory_ids = []
    for factory in factories:
        cursor.execute('SELECT id FROM factories WHERE name = ?', (factory[0],))
        existing = cursor.fetchone()
        if not existing:
            cursor.execute('INSERT INTO factories (name, address, phone) VALUES (?, ?, ?)', factory)
            factory_ids.append(cursor.lastrowid)
        else:
            factory_ids.append(existing[0])
    
    # Örnek kullanıcılar (fabrika yöneticileri)
    managers = [
        ('manager_abc', 'manager123', 'manager', factory_ids[0], 'Ahmet Yılmaz'),
        ('manager_delta', 'manager123', 'manager', factory_ids[1], 'Mehmet Demir'),
        ('manager_nova', 'manager123', 'manager', factory_ids[2], 'Ayşe Kaya')
    ]
    
    for manager in managers:
        cursor.execute('SELECT id FROM users WHERE username = ?', (manager[0],))
        if not cursor.fetchone():
            hashed_password = generate_password_hash(manager[1])
            cursor.execute('INSERT INTO users (username, password, role, factory_id, name) VALUES (?, ?, ?, ?, ?)',
                         (manager[0], hashed_password, manager[2], manager[3], manager[4]))
    
    # Örnek teknisyenler
    technicians = [
        ('tech1', 'tech123', 'technician', None, 'Ali Teknisyen'),
        ('tech2', 'tech123', 'technician', None, 'Veli Bakım'),
        ('tech3', 'tech123', 'technician', None, 'Fatma Onarım')
    ]
    
    for tech in technicians:
        cursor.execute('SELECT id FROM users WHERE username = ?', (tech[0],))
        if not cursor.fetchone():
            hashed_password = generate_password_hash(tech[1])
            cursor.execute('INSERT INTO users (username, password, role, factory_id, name) VALUES (?, ?, ?, ?, ?)',
                         (tech[0], hashed_password, tech[2], tech[3], tech[4]))
    
    # Örnek makineler
    machines_data = [
        (factory_ids[0], 'CNC Tezgahı 1', 'CNC Tezgahı', 'CNC-001', 'SN-001', 'aktif', 30, None),
        (factory_ids[0], 'Pres Makinesi 1', 'Pres Makinesi', 'PRES-001', 'SN-002', 'aktif', 45, None),
        (factory_ids[1], 'Dolum Hattı 1', 'Dolum Hattı', 'DOL-001', 'SN-003', 'aktif', 60, None),
        (factory_ids[1], 'Paketleme Hattı 1', 'Paketleme Hattı', 'PAK-001', 'SN-004', 'aktif', 30, None),
        (factory_ids[2], 'Boyama Robotu 1', 'Boyama Robotu', 'BOY-001', 'SN-005', 'aktif', 90, None),
        (factory_ids[2], 'Kesme Makinesi 1', 'Kesme Makinesi', 'KES-001', 'SN-006', 'aktif', 30, None)
    ]
    
    for machine in machines_data:
        cursor.execute('SELECT id FROM machines WHERE serial_number = ?', (machine[4],))
        if not cursor.fetchone():
            cursor.execute('''INSERT INTO machines (factory_id, name, type, model_number, serial_number, 
                          status, maintenance_interval_days, last_maintenance_date) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', machine)
    
    conn.commit()
    conn.close()

# Login sayfası
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            
            if not username or not password:
                flash('Lütfen kullanıcı adı ve şifre girin!', 'error')
                return render_template('login.html')
            
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            conn.close()
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                session['factory_id'] = user['factory_id']
                session['name'] = user['name']
                
                if user['role'] == 'manager':
                    return redirect(url_for('factory_dashboard'))
                elif user['role'] == 'technician':
                    return redirect(url_for('technician_dashboard'))
            else:
                flash('Kullanıcı adı veya şifre hatalı!', 'error')
        except Exception as e:
            flash('Giriş sırasında bir hata oluştu! Lütfen tekrar deneyin.', 'error')
            print(f"Login error: {e}")
    
    return render_template('login.html')

# Kayıt sayfası
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            role = request.form.get('role', '').strip()
            name = request.form.get('name', '').strip()
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            confirm_password = request.form.get('confirm_password', '').strip()
            
            # Temel alan kontrolü
            if not role or not name or not username or not password or not confirm_password:
                flash('Lütfen tüm gerekli alanları doldurun!', 'error')
                return render_template('register.html')
            
            # Şifre kontrolü
            if password != confirm_password:
                flash('Şifreler eşleşmiyor!', 'error')
                return render_template('register.html')
            
            if len(password) < 6:
                flash('Şifre en az 6 karakter olmalıdır!', 'error')
                return render_template('register.html')
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Kullanıcı adı kontrolü
            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if cursor.fetchone():
                flash('Bu kullanıcı adı zaten kullanılıyor!', 'error')
                conn.close()
                return render_template('register.html')
            
            factory_id = None
            
            # Fabrika yöneticisi ise fabrika oluştur
            if role == 'manager':
                factory_name = request.form.get('factory_name', '').strip()
                if not factory_name:
                    flash('Fabrika adı gereklidir!', 'error')
                    conn.close()
                    return render_template('register.html')
                
                factory_address = request.form.get('factory_address', '').strip()
                factory_phone = request.form.get('factory_phone', '').strip()
                
                # Fabrika adı kontrolü
                cursor.execute('SELECT id FROM factories WHERE name = ?', (factory_name,))
                existing_factory = cursor.fetchone()
                if existing_factory:
                    flash('Bu fabrika adı zaten kullanılıyor!', 'error')
                    conn.close()
                    return render_template('register.html')
                
                # Yeni fabrika oluştur
                cursor.execute('INSERT INTO factories (name, address, phone) VALUES (?, ?, ?)',
                             (factory_name, factory_address, factory_phone))
                factory_id = cursor.lastrowid
            
            # Kullanıcı oluştur
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO users (username, password, role, factory_id, name) VALUES (?, ?, ?, ?, ?)',
                         (username, hashed_password, role, factory_id, name))
            
            conn.commit()
            conn.close()
            
            flash('Kayıt başarıyla oluşturuldu! Lütfen giriş yapın.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Kayıt sırasında bir hata oluştu! Lütfen tekrar deneyin.', 'error')
            print(f"Register error: {e}")
    
    return render_template('register.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Fabrika yöneticisi dashboard
@app.route('/factory/dashboard')
def factory_dashboard():
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Fabrika bilgileri
    cursor.execute('SELECT * FROM factories WHERE id = ?', (factory_id,))
    factory = cursor.fetchone()
    
    # İstatistikler
    cursor.execute('SELECT COUNT(*) as total FROM machines WHERE factory_id = ?', (factory_id,))
    total_machines = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM machines WHERE factory_id = ? AND status = "aktif"', (factory_id,))
    active_machines = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM maintenance_records WHERE factory_id = ?', (factory_id,))
    total_records = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM maintenance_records WHERE factory_id = ? AND status = "beklemede"', (factory_id,))
    pending_records = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM maintenance_records WHERE factory_id = ? AND status = "devam_ediyor"', (factory_id,))
    in_progress_records = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM maintenance_records WHERE factory_id = ? AND status = "tamamlandi"', (factory_id,))
    completed_records = cursor.fetchone()['total']
    
    # Makineler
    search_query = request.args.get('search', '').strip()
    if search_query:
        cursor.execute('''SELECT * FROM machines WHERE factory_id = ? 
                         AND (name LIKE ? OR type LIKE ? OR model_number LIKE ? OR serial_number LIKE ?) 
                         ORDER BY created_at DESC''', 
                      (factory_id, f'%{search_query}%', f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute('SELECT * FROM machines WHERE factory_id = ? ORDER BY created_at DESC', (factory_id,))
    machines = cursor.fetchall()
    
    # Bakım kayıtları
    status_filter = request.args.get('status', '').strip()
    if status_filter:
        cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, 
                         u.name as technician_name 
                         FROM maintenance_records mr
                         JOIN machines m ON mr.machine_id = m.id
                         LEFT JOIN users u ON mr.technician_id = u.id
                         WHERE mr.factory_id = ? AND mr.status = ?
                         ORDER BY mr.reported_date DESC''', (factory_id, status_filter))
    else:
        cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, 
                         u.name as technician_name 
                         FROM maintenance_records mr
                         JOIN machines m ON mr.machine_id = m.id
                         LEFT JOIN users u ON mr.technician_id = u.id
                         WHERE mr.factory_id = ?
                         ORDER BY mr.reported_date DESC''', (factory_id,))
    records = cursor.fetchall()
    
    conn.close()
    
    stats = {
        'total_machines': total_machines,
        'active_machines': active_machines,
        'total_records': total_records,
        'pending_records': pending_records,
        'in_progress_records': in_progress_records,
        'completed_records': completed_records
    }
    
    # Yaklaşan bakım tarihlerini hesapla
    upcoming_maintenance = []
    today = datetime.now().date()
    for machine in machines:
        if machine['last_maintenance_date']:
            last_date = datetime.strptime(machine['last_maintenance_date'], '%Y-%m-%d').date()
            next_maintenance = last_date + timedelta(days=machine['maintenance_interval_days'])
            days_until = (next_maintenance - today).days
            
            if days_until <= 30:  # 30 gün içinde bakım gereken makineler
                upcoming_maintenance.append({
                    'machine': machine,
                    'next_maintenance_date': next_maintenance.strftime('%Y-%m-%d'),
                    'days_until': days_until,
                    'priority': 'yuksek' if days_until <= 7 else 'normal' if days_until <= 15 else 'dusuk'
                })
        elif machine['status'] == 'aktif':  # Hiç bakım yapılmamış aktif makineler
            upcoming_maintenance.append({
                'machine': machine,
                'next_maintenance_date': None,
                'days_until': -1,
                'priority': 'yuksek'
            })
    
    # Grafik verileri
    ariza_machines = sum(1 for m in machines if m['status'] == 'arizali')
    bekleme_machines = total_machines - active_machines - ariza_machines
    
    chart_data = {
        'status_distribution': {
            'aktif': active_machines,
            'beklemede': bekleme_machines,
            'arizali': ariza_machines
        },
        'record_status': {
            'beklemede': pending_records,
            'devam_ediyor': in_progress_records,
            'tamamlandi': completed_records
        }
    }
    
    return render_template('factory_dashboard.html', factory=factory, machines=machines, records=records, 
                         stats=stats, search_query=search_query, status_filter=status_filter, 
                         upcoming_maintenance=upcoming_maintenance[:5], chart_data=chart_data)

# Makine ekleme
@app.route('/factory/machine/add', methods=['GET', 'POST'])
def add_machine():
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        factory_id = session['factory_id']
        name = request.form['name']
        type = request.form['type']
        model_number = request.form.get('model_number', '')
        serial_number = request.form.get('serial_number', '')
        status = request.form.get('status', 'aktif')
        maintenance_interval_days = int(request.form.get('maintenance_interval_days', 30))
        last_maintenance_date = request.form.get('last_maintenance_date') or None
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO machines (factory_id, name, type, model_number, serial_number, 
                      status, maintenance_interval_days, last_maintenance_date) 
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (factory_id, name, type, model_number, serial_number, status, 
                       maintenance_interval_days, last_maintenance_date))
        conn.commit()
        conn.close()
        
        flash('Makine başarıyla eklendi!', 'success')
        return redirect(url_for('factory_dashboard'))
    
    return render_template('add_machine.html')

# Makine düzenleme
@app.route('/factory/machine/<int:machine_id>/edit', methods=['GET', 'POST'])
def edit_machine(machine_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Makineyi kontrol et
    cursor.execute('SELECT * FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
    machine = cursor.fetchone()
    
    if not machine:
        flash('Makine bulunamadı!', 'error')
        conn.close()
        return redirect(url_for('factory_dashboard'))
    
    if request.method == 'POST':
        name = request.form['name']
        type = request.form['type']
        model_number = request.form.get('model_number', '')
        serial_number = request.form.get('serial_number', '')
        status = request.form.get('status', 'aktif')
        maintenance_interval_days = int(request.form.get('maintenance_interval_days', 30))
        last_maintenance_date = request.form.get('last_maintenance_date') or None
        
        cursor.execute('''UPDATE machines SET name = ?, type = ?, model_number = ?, serial_number = ?, 
                      status = ?, maintenance_interval_days = ?, last_maintenance_date = ?
                      WHERE id = ? AND factory_id = ?''',
                      (name, type, model_number, serial_number, status, maintenance_interval_days, 
                       last_maintenance_date, machine_id, factory_id))
        conn.commit()
        conn.close()
        
        flash('Makine başarıyla güncellendi!', 'success')
        return redirect(url_for('factory_dashboard'))
    
    conn.close()
    return render_template('edit_machine.html', machine=machine)

# Makine silme
@app.route('/factory/machine/<int:machine_id>/delete', methods=['POST'])
def delete_machine(machine_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Makineyi kontrol et
    cursor.execute('SELECT * FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
    machine = cursor.fetchone()
    
    if machine:
        # İlişkili kayıtları kontrol et
        cursor.execute('SELECT COUNT(*) as count FROM maintenance_records WHERE machine_id = ?', (machine_id,))
        record_count = cursor.fetchone()['count']
        
        if record_count > 0:
            flash('Bu makineye ait bakım kayıtları bulunduğu için silinemez!', 'error')
        else:
            cursor.execute('DELETE FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
            conn.commit()
            flash('Makine başarıyla silindi!', 'success')
    else:
        flash('Makine bulunamadı!', 'error')
    
    conn.close()
    return redirect(url_for('factory_dashboard'))

# Makine detay sayfası
@app.route('/factory/machine/<int:machine_id>')
def machine_detail(machine_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Makine bilgileri
    cursor.execute('SELECT * FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
    machine = cursor.fetchone()
    
    if not machine:
        flash('Makine bulunamadı!', 'error')
        conn.close()
        return redirect(url_for('factory_dashboard'))
    
    # Makine bakım kayıtları
    cursor.execute('''SELECT mr.*, u.name as technician_name 
                     FROM maintenance_records mr
                     LEFT JOIN users u ON mr.technician_id = u.id
                     WHERE mr.machine_id = ?
                     ORDER BY mr.reported_date DESC''', (machine_id,))
    records = cursor.fetchall()
    
    conn.close()
    
    return render_template('machine_detail.html', machine=machine, records=records)

# Kayıt detay sayfası
@app.route('/factory/record/<int:record_id>')
def record_detail(record_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Kayıt bilgileri
    cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, m.model_number, 
                     m.serial_number, m.status as machine_status,
                     f.name as factory_name, f.address as factory_address, f.phone as factory_phone,
                     u.name as technician_name
                     FROM maintenance_records mr
                     JOIN machines m ON mr.machine_id = m.id
                     JOIN factories f ON mr.factory_id = f.id
                     LEFT JOIN users u ON mr.technician_id = u.id
                     WHERE mr.id = ? AND mr.factory_id = ?''', (record_id, factory_id))
    record = cursor.fetchone()
    
    conn.close()
    
    if not record:
        flash('Kayıt bulunamadı!', 'error')
        return redirect(url_for('factory_dashboard'))
    
    return render_template('record_detail.html', record=record)

# Bakım Takvimi
@app.route('/factory/maintenance/calendar')
def maintenance_calendar():
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    
    # Tüm makineler
    cursor.execute('SELECT * FROM machines WHERE factory_id = ?', (factory_id,))
    machines = cursor.fetchall()
    
    # Yaklaşan bakım tarihleri
    upcoming_maintenance = []
    today = datetime.now().date()
    
    for machine in machines:
        if machine['last_maintenance_date']:
            last_date = datetime.strptime(machine['last_maintenance_date'], '%Y-%m-%d').date()
            next_maintenance = last_date + timedelta(days=machine['maintenance_interval_days'])
            days_until = (next_maintenance - today).days
            
            upcoming_maintenance.append({
                'machine': machine,
                'next_maintenance_date': next_maintenance.strftime('%Y-%m-%d'),
                'days_until': days_until,
                'is_overdue': days_until < 0,
                'is_urgent': days_until <= 7,
                'priority': 'yuksek' if days_until <= 7 else 'normal' if days_until <= 15 else 'dusuk'
            })
        elif machine['status'] == 'aktif':
            upcoming_maintenance.append({
                'machine': machine,
                'next_maintenance_date': None,
                'days_until': -1,
                'is_overdue': True,
                'is_urgent': True,
                'priority': 'yuksek'
            })
    
    # Tarihe göre sırala
    def sort_key(x):
        if x['next_maintenance_date']:
            return x['next_maintenance_date']
        return '9999-12-31'  # None olanları en sona at
    upcoming_maintenance.sort(key=sort_key)
    
    conn.close()
    
    return render_template('maintenance_calendar.html', upcoming_maintenance=upcoming_maintenance)

# QR Kod Oluşturma
@app.route('/factory/machine/<int:machine_id>/qr')
def machine_qr_code(machine_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    cursor.execute('SELECT * FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
    machine = cursor.fetchone()
    conn.close()
    
    if not machine:
        flash('Makine bulunamadı!', 'error')
        return redirect(url_for('factory_dashboard'))
    
    if not QR_AVAILABLE:
        flash('QR kod özelliği için qrcode kütüphanesi gerekli! Lütfen "pip install qrcode Pillow" komutunu çalıştırın.', 'error')
        return redirect(url_for('factory_dashboard'))
    
    # QR kod içeriği
    qr_data = f"Makine: {machine['name']}\nTür: {machine['type']}\nModel: {machine['model_number'] or 'N/A'}\nSeri: {machine['serial_number'] or 'N/A'}\nFabrika ID: {factory_id}\nMakine ID: {machine_id}"
    
    # QR kod oluştur
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    
    return send_file(img_io, mimetype='image/png')

# Makine QR Kod Sayfası
@app.route('/factory/machine/<int:machine_id>/qr-page')
def machine_qr_page(machine_id):
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    cursor.execute('SELECT * FROM machines WHERE id = ? AND factory_id = ?', (machine_id, factory_id))
    machine = cursor.fetchone()
    conn.close()
    
    if not machine:
        flash('Makine bulunamadı!', 'error')
        return redirect(url_for('factory_dashboard'))
    
    return render_template('machine_qr.html', machine=machine)

# Bakım/Arıza kaydı oluşturma
@app.route('/factory/maintenance/create', methods=['GET', 'POST'])
def create_maintenance_record():
    if 'user_id' not in session or session['role'] != 'manager':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    factory_id = session['factory_id']
    cursor.execute('SELECT * FROM machines WHERE factory_id = ?', (factory_id,))
    machines = cursor.fetchall()
    
    if request.method == 'POST':
        machine_id = int(request.form['machine_id'])
        record_type = request.form['type']
        description = request.form.get('description', '')
        priority = request.form.get('priority', 'normal')
        
        cursor.execute('''INSERT INTO maintenance_records (machine_id, factory_id, type, description, priority, status) 
                      VALUES (?, ?, ?, ?, ?, ?)''',
                      (machine_id, factory_id, record_type, description, priority, 'beklemede'))
        conn.commit()
        conn.close()
        
        flash('Bakım/Arıza kaydı başarıyla oluşturuldu!', 'success')
        return redirect(url_for('factory_dashboard'))
    
    conn.close()
    return render_template('create_maintenance_record.html', machines=machines)

# Teknisyen dashboard
@app.route('/technician/dashboard')
def technician_dashboard():
    if 'user_id' not in session or session['role'] != 'technician':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    technician_id = session['user_id']
    
    # Teknisyene atanan kayıtlar
    cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, m.serial_number,
                     f.name as factory_name 
                     FROM maintenance_records mr
                     JOIN machines m ON mr.machine_id = m.id
                     JOIN factories f ON mr.factory_id = f.id
                     WHERE mr.technician_id = ?
                     ORDER BY 
                         CASE mr.priority 
                             WHEN 'yuksek' THEN 1 
                             WHEN 'normal' THEN 2 
                             WHEN 'dusuk' THEN 3 
                         END,
                         mr.reported_date DESC''', (technician_id,))
    assigned_records = cursor.fetchall()
    
    # Atanmamış bekleyen kayıtlar
    cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, m.serial_number,
                     f.name as factory_name 
                     FROM maintenance_records mr
                     JOIN machines m ON mr.machine_id = m.id
                     JOIN factories f ON mr.factory_id = f.id
                     WHERE mr.technician_id IS NULL AND mr.status = 'beklemede'
                     ORDER BY 
                         CASE mr.priority 
                             WHEN 'yuksek' THEN 1 
                             WHEN 'normal' THEN 2 
                             WHEN 'dusuk' THEN 3 
                         END,
                         mr.reported_date DESC''')
    unassigned_records = cursor.fetchall()
    
    conn.close()
    
    return render_template('technician_dashboard.html', assigned_records=assigned_records, unassigned_records=unassigned_records)

# Teknisyen kayıt detayı ve güncelleme
@app.route('/technician/record/<int:record_id>', methods=['GET', 'POST'])
def technician_record_detail(record_id):
    if 'user_id' not in session or session['role'] != 'technician':
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        status = request.form['status']
        technician_id = session['user_id']
        
        # Eğer kayıt atanmamışsa, önce teknisyene ata
        cursor.execute('SELECT technician_id FROM maintenance_records WHERE id = ?', (record_id,))
        current_record = cursor.fetchone()
        
        if status == 'tamamlandi':
            cursor.execute('''UPDATE maintenance_records 
                          SET status = ?, technician_id = ?, completed_date = ? 
                          WHERE id = ?''',
                          (status, technician_id, datetime.now(), record_id))
        else:
            # Eğer kayıt atanmamışsa ve durum değiştiriliyorsa, teknisyene ata
            if not current_record['technician_id']:
                cursor.execute('''UPDATE maintenance_records 
                              SET status = ?, technician_id = ? 
                              WHERE id = ?''',
                              (status, technician_id, record_id))
            else:
                cursor.execute('''UPDATE maintenance_records 
                              SET status = ? 
                              WHERE id = ? AND technician_id = ?''',
                              (status, record_id, technician_id))
        
        conn.commit()
        conn.close()
        
        flash('Kayıt başarıyla güncellendi!', 'success')
        return redirect(url_for('technician_dashboard'))
    
    # Kayıt detayları
    cursor.execute('''SELECT mr.*, m.name as machine_name, m.type as machine_type, m.model_number, 
                     m.serial_number, m.status as machine_status,
                     f.name as factory_name, f.address as factory_address, f.phone as factory_phone
                     FROM maintenance_records mr
                     JOIN machines m ON mr.machine_id = m.id
                     JOIN factories f ON mr.factory_id = f.id
                     WHERE mr.id = ?''', (record_id,))
    record = cursor.fetchone()
    
    conn.close()
    
    if not record:
        flash('Kayıt bulunamadı!', 'error')
        return redirect(url_for('technician_dashboard'))
    
    return render_template('technician_record_detail.html', record=record)

# Teknisyen kayıt atama
@app.route('/technician/record/<int:record_id>/assign', methods=['POST'])
def assign_record(record_id):
    if 'user_id' not in session or session['role'] != 'technician':
        return redirect(url_for('login'))
    
    technician_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''UPDATE maintenance_records 
                      SET technician_id = ?, status = 'devam_ediyor' 
                      WHERE id = ? AND (technician_id IS NULL OR technician_id = ?)''',
                   (technician_id, record_id, technician_id))
    
    conn.commit()
    conn.close()
    
    flash('Kayıt size atandı!', 'success')
    return redirect(url_for('technician_dashboard'))

if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE']):
        init_db()
        insert_sample_data()
        print("Veritabanı oluşturuldu ve örnek veriler eklendi!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

