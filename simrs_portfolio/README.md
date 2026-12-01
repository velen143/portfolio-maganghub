# SIMRS Klinik Sehat — Portfolio Demo

Aplikasi demo SIMRS berbasis Flask, Tailwind CSS CDN, dan MySQL. Seluruh identitas, nomor rekam medis, alamat, tagihan, dan pembayaran dalam project ini adalah **data dummy**. Bukan aplikasi klinis/produksi dan tidak boleh digunakan untuk data pasien sungguhan.

## Fitur
- Dashboard statistik dan pendaftaran terbaru
- CRUD dasar pasien (tambah dan cari)
- Pendaftaran kunjungan pasien
- Data kamar/tempat tidur (tambah dan lihat)
- Pembuatan tagihan dan pembayaran simulasi
- MySQL relational schema dengan foreign keys
- Responsive layout

## Menjalankan lokal

1. Install Python 3.10+ dan MySQL 8+.
2. Buat virtual environment dan install dependency:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # Git Bash / macOS / Linux
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Import database. Dari terminal MySQL:

   ```bash
   mysql -u root -p < schema.sql
   ```
4. Set environment variables berdasarkan `.env.example` (Flask tidak membaca `.env` otomatis tanpa package tambahan). Contoh PowerShell:

   ```powershell
   $env:DB_HOST="127.0.0.1"
   $env:DB_USER="root"
   $env:DB_PASSWORD="password_mysql_anda"
   $env:DB_NAME="simrs_demo"
   $env:SECRET_KEY="ganti-dengan-secret-yang-panjang"
   python app.py
   ```
5. Buka `http://127.0.0.1:5000`.

## Deploy publik (PythonAnywhere)

1. Buat akun di PythonAnywhere dan buat web app Python (pilih versi Python yang sesuai).
2. Upload project atau clone repository GitHub ke direktori home.
3. Buat virtualenv, lalu install `requirements.txt`.
4. Buat MySQL database dari tab **Databases**. Import `schema.sql` melalui console MySQL atau tool import yang tersedia. Untuk hosting lain, buat MySQL managed database.
5. Pada tab **Web** → WSGI configuration, ubah path project dan import aplikasi Flask. Contoh:

   ```python
   import sys
   project_home = '/home/USERNAME/simrs_portfolio'
   if project_home not in sys.path:
       sys.path.insert(0, project_home)
   from app import app as application
   ```
6. Pada konfigurasi web app / environment variables, set `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, dan `SECRET_KEY` sesuai kredensial MySQL hosting. Jangan commit password ke GitHub.
7. Atur virtualenv di tab Web, reload aplikasi, lalu buka domain publik yang diberikan hosting.

**Catatan penting:** PythonAnywhere MySQL memiliki host dan nama database khusus akun; gunakan nilai dari tab Databases, bukan otomatis `127.0.0.1`. Paket/fitur hosting gratis dapat berubah dan akses database eksternal mungkin dibatasi. Pastikan paket yang dipilih mendukung aplikasi Flask dan MySQL.

## Batasan keamanan / portofolio
- Tidak ada login/role-based access control pada starter demo ini.
- Pembayaran hanya mengubah status invoice menjadi lunas; tidak terhubung ke payment gateway.
- Tidak ada rekam medis klinis, resep, hasil lab, atau integrasi BPJS.
- Jangan publikasikan data pasien asli. Untuk produksi dibutuhkan autentikasi, audit log, enkripsi, backup, validasi dan otorisasi, perlindungan data, serta review keamanan dan kepatuhan yang relevan.
