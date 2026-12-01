import os
from datetime import datetime
from decimal import Decimal
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'simrs-demo-change-this-key')

DB_CONFIG = {
    'host': os.getenv('DB_HOST', '127.0.0.1'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'simrs_demo'),
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def query(sql, params=(), one=False):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        data = cur.fetchone() if one else cur.fetchall()
        return data
    finally:
        cur.close(); conn.close()

def execute(sql, params=()):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close(); conn.close()

@app.template_filter('rupiah')
def rupiah(value):
    try: return 'Rp ' + f'{int(value):,}'.replace(',', '.')
    except (TypeError, ValueError): return 'Rp 0'

@app.template_filter('date_id')
def date_id(value):
    if not value: return '-'
    try: return value.strftime('%d %b %Y')
    except AttributeError: return value

@app.route('/')
def dashboard():
    try:
        stats = {
            'patients': query('SELECT COUNT(*) n FROM patients', one=True)['n'],
            'registrations': query("SELECT COUNT(*) n FROM registrations WHERE DATE(registration_date)=CURDATE()", one=True)['n'],
            'available_rooms': query("SELECT COUNT(*) n FROM rooms WHERE status='Tersedia'", one=True)['n'],
            'unpaid': query("SELECT COALESCE(SUM(total),0) n FROM bills WHERE status='Belum Dibayar'", one=True)['n'],
        }
        recent = query('''SELECT r.id, r.registration_code, r.registration_date, r.service_type, r.status,
                         p.medical_record_no, p.full_name FROM registrations r JOIN patients p ON p.id=r.patient_id
                         ORDER BY r.registration_date DESC LIMIT 6''')
    except Error as e:
        flash('Database belum terhubung. Pastikan MySQL aktif dan schema simrs_demo sudah diimpor.', 'warning')
        stats = {'patients': 0, 'registrations': 0, 'available_rooms': 0, 'unpaid': 0}; recent=[]
    return render_template('dashboard.html', stats=stats, recent=recent, page='dashboard')

@app.route('/patients', methods=['GET','POST'])
def patients():
    if request.method == 'POST':
        try:
            execute('''INSERT INTO patients (medical_record_no, full_name, birth_date, gender, phone, address)
                      VALUES (%s,%s,%s,%s,%s,%s)''', (
                request.form['medical_record_no'].strip(), request.form['full_name'].strip(),
                request.form.get('birth_date') or None, request.form['gender'],
                request.form.get('phone','').strip(), request.form.get('address','').strip()))
            flash('Pasien berhasil ditambahkan.', 'success')
        except Error as e: flash('Gagal menyimpan pasien. Nomor rekam medis mungkin sudah digunakan.', 'error')
        return redirect(url_for('patients'))
    search = request.args.get('q','').strip()
    rows = query('''SELECT * FROM patients WHERE full_name LIKE %s OR medical_record_no LIKE %s
                    ORDER BY created_at DESC LIMIT 100''', (f'%{search}%', f'%{search}%'))
    return render_template('patients.html', patients=rows, q=search, page='patients')

@app.route('/registrations', methods=['GET','POST'])
def registrations():
    if request.method == 'POST':
        try:
            patient_id = int(request.form['patient_id'])
            code = 'REG-' + datetime.now().strftime('%y%m%d%H%M%S')
            execute('INSERT INTO registrations (registration_code, patient_id, service_type, doctor_name, status) VALUES (%s,%s,%s,%s,%s)',
                    (code, patient_id, request.form['service_type'], request.form.get('doctor_name','').strip(), 'Menunggu'))
            flash('Pendaftaran berhasil dibuat dengan kode ' + code, 'success')
        except (Error, ValueError): flash('Pendaftaran gagal. Periksa data yang dimasukkan.', 'error')
        return redirect(url_for('registrations'))
    people = query('SELECT id, medical_record_no, full_name FROM patients ORDER BY full_name')
    rows = query('''SELECT r.*, p.full_name, p.medical_record_no FROM registrations r JOIN patients p ON p.id=r.patient_id
                    ORDER BY r.registration_date DESC LIMIT 100''')
    return render_template('registrations.html', patients=people, registrations=rows, page='registrations')

@app.route('/rooms', methods=['GET','POST'])
def rooms():
    if request.method == 'POST':
        try:
            execute('INSERT INTO rooms (room_number, room_class, daily_rate, status) VALUES (%s,%s,%s,%s)',
                    (request.form['room_number'].strip(), request.form['room_class'], Decimal(request.form['daily_rate']), request.form['status']))
            flash('Kamar berhasil ditambahkan.', 'success')
        except (Error, ValueError): flash('Gagal menambahkan kamar. Nomor kamar mungkin sudah ada.', 'error')
        return redirect(url_for('rooms'))
    rows = query('SELECT * FROM rooms ORDER BY room_number')
    return render_template('rooms.html', rooms=rows, page='rooms')

@app.route('/billing', methods=['GET','POST'])
def billing():
    if request.method == 'POST':
        try:
            patient_id = int(request.form['patient_id'])
            amount = Decimal(request.form['total'])
            execute('INSERT INTO bills (bill_code, patient_id, description, total, status) VALUES (%s,%s,%s,%s,%s)',
                    ('INV-' + datetime.now().strftime('%y%m%d%H%M%S'), patient_id, request.form['description'].strip(), amount, 'Belum Dibayar'))
            flash('Tagihan berhasil dibuat.', 'success')
        except (Error, ValueError): flash('Gagal membuat tagihan.', 'error')
        return redirect(url_for('billing'))
    people = query('SELECT id, medical_record_no, full_name FROM patients ORDER BY full_name')
    bills = query('''SELECT b.*, p.full_name, p.medical_record_no FROM bills b JOIN patients p ON p.id=b.patient_id
                     ORDER BY b.created_at DESC LIMIT 100''')
    return render_template('billing.html', patients=people, bills=bills, page='billing')

@app.post('/billing/<int:bill_id>/pay')
def pay_bill(bill_id):
    try:
        bill = query('SELECT * FROM bills WHERE id=%s', (bill_id,), one=True)
        if bill and bill['status'] == 'Belum Dibayar':
            execute("INSERT INTO payments (bill_id, amount, payment_method, status) VALUES (%s,%s,%s,'Simulasi Berhasil')",
                    (bill_id, bill['total'], request.form.get('payment_method','Tunai')))
            execute("UPDATE bills SET status='Lunas' WHERE id=%s", (bill_id,))
            flash('Pembayaran simulasi berhasil. Tidak ada transaksi uang sungguhan.', 'success')
        else: flash('Tagihan tidak ditemukan atau sudah lunas.', 'warning')
    except Error: flash('Pembayaran gagal diproses.', 'error')
    return redirect(url_for('billing'))

@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', page=''), 500

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG','0') == '1')
