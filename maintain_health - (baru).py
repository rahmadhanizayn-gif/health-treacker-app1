"""
APLIKASI MAINTAIN HEALTH - VERSION LENGKAP
Dengan izin device REAL dan semua fitur
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import datetime
import os
import json
import threading
import time
import subprocess
import sys
from tkinter import font as tkfont

# ==================== INSTALL LIBRARY OTOMATIS ====================
def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        print(f"📦 Menginstall {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    finally:
        globals()[package] = __import__(package)

# Install library yang diperlukan
try:
    import cv2
    from PIL import Image, ImageTk
    import pyaudio
    import geocoder
    from plyer import notification
    import requests
except ImportError as e:
    print(f"⚠️ Beberapa library tidak terinstall. Install manual: pip install opencv-python pillow pyaudio geocoder plyer requests")
    # Fallback mode (tanpa device real)
    cv2 = None
    Image = None
    ImageTk = None
    pyaudio = None
    geocoder = None
    notification = None
    requests = None

# ==================== KONFIGURASI DATABASE ====================
DB_FILE = 'maintain_health.db'

def init_database():
    """Inisialisasi database dan tabel"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Tabel users
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    )''')
    
    # Tabel data_diri
    c.execute('''CREATE TABLE IF NOT EXISTS data_diri (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        nama TEXT,
        tgl_lahir TEXT,
        jk TEXT,
        alergi TEXT,
        goldar TEXT,
        rpd TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Tabel monitoring
    c.execute('''CREATE TABLE IF NOT EXISTS monitoring (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        suhu REAL,
        berat REAL,
        tinggi REAL,
        saturasi INTEGER,
        tensi TEXT,
        goldar TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Tabel keluhan
    c.execute('''CREATE TABLE IF NOT EXISTS keluhan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        keluhan TEXT,
        mulai TEXT,
        frekuensi TEXT,
        nyeri INTEGER,
        lokasi TEXT,
        gejala TEXT,
        pernah TEXT,
        konsumsi_obat TEXT,
        nama_obat TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Tabel pengingat
    c.execute('''CREATE TABLE IF NOT EXISTS pengingat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        judul TEXT,
        waktu TEXT,
        aktif BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    conn.commit()
    conn.close()

# ==================== FUNGSI DATABASE ====================

def get_user_by_email(email):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    return user

def get_user_by_phone(phone):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE phone = ?", (phone,))
    user = c.fetchone()
    conn.close()
    return user

def get_user(email, password):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE (email = ? OR phone = ?) AND password = ?", 
              (email, email, password))
    user = c.fetchone()
    conn.close()
    return user

def create_user(name, email, phone, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO users (name, email, phone, password, created_at, last_login) VALUES (?, ?, ?, ?, ?, ?)",
             (name, email, phone, password, datetime.datetime.now(), datetime.datetime.now()))
    user_id = c.lastrowid
    conn.commit()
    conn.close()
    return user_id

def update_last_login(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE users SET last_login = ? WHERE id = ?", 
             (datetime.datetime.now(), user_id))
    conn.commit()
    conn.close()

def save_data_diri(user_id, data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM data_diri WHERE user_id = ?", (user_id,))
    c.execute('''
        INSERT INTO data_diri (user_id, nama, tgl_lahir, jk, alergi, goldar, rpd)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, data['nama'], data['tgl_lahir'], data['jk'], 
          data['alergi'], data['goldar'], data['rpd']))
    conn.commit()
    conn.close()

def get_data_diri(user_id):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM data_diri WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
    data = c.fetchone()
    conn.close()
    return data

def save_monitoring(user_id, data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO monitoring (user_id, suhu, berat, tinggi, saturasi, tensi, goldar)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, data['suhu'], data['berat'], data['tinggi'], 
          data['saturasi'], data['tensi'], data['goldar']))
    conn.commit()
    conn.close()

def get_monitoring(user_id, limit=10):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''
        SELECT * FROM monitoring 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (user_id, limit))
    data = c.fetchall()
    conn.close()
    return data

def save_keluhan(user_id, data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    gejala_json = json.dumps(data['gejala'])
    c.execute('''
        INSERT INTO keluhan (
            user_id, keluhan, mulai, frekuensi, nyeri, lokasi, 
            gejala, pernah, konsumsi_obat, nama_obat
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, data['keluhan'], data['mulai'], data['frekuensi'],
          data['nyeri'], data['lokasi'], gejala_json, data['pernah'],
          data['konsumsi_obat'], data['nama_obat']))
    conn.commit()
    conn.close()

def get_keluhan(user_id, limit=10):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''
        SELECT * FROM keluhan 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (user_id, limit))
    data = c.fetchall()
    conn.close()
    return data

def save_pengingat(user_id, judul, waktu):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO pengingat (user_id, judul, waktu, aktif)
        VALUES (?, ?, ?, 1)
    ''', (user_id, judul, waktu))
    conn.commit()
    conn.close()
    return c.lastrowid

def get_pengingat(user_id, aktif_only=True):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    if aktif_only:
        c.execute('''
            SELECT * FROM pengingat 
            WHERE user_id = ? AND aktif = 1
            ORDER BY waktu
        ''', (user_id,))
    else:
        c.execute('''
            SELECT * FROM pengingat 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
    data = c.fetchall()
    conn.close()
    return data

def nonaktifkan_pengingat(pengingat_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE pengingat SET aktif = 0 WHERE id = ?", (pengingat_id,))
    conn.commit()
    conn.close()

# ==================== FUNGSI IZIN DEVICE ====================

def check_camera():
    """Cek kamera REAL"""
    if cv2 is None:
        return False, "OpenCV tidak terinstall"
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                return True, "Kamera berfungsi"
            else:
                return False, "Kamera tidak dapat mengambil gambar"
        else:
            return False, "Kamera tidak ditemukan"
    except Exception as e:
        return False, str(e)

def check_microphone():
    """Cek mikrofon REAL"""
    if pyaudio is None:
        return False, "PyAudio tidak terinstall"
    try:
        p = pyaudio.PyAudio()
        info = p.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        input_devices = 0
        for i in range(num_devices):
            device_info = p.get_device_info_by_host_api_device_index(0, i)
            if device_info.get('maxInputChannels') > 0:
                input_devices += 1
        p.terminate()
        if input_devices > 0:
            return True, f"{input_devices} mikrofon ditemukan"
        else:
            return False, "Tidak ada mikrofon"
    except Exception as e:
        return False, str(e)

def check_location():
    """Cek lokasi REAL"""
    if geocoder is None:
        return False, "Geocoder tidak terinstall", None
    try:
        g = geocoder.ip('me')
        if g.ok:
            data = {
                'city': g.city,
                'country': g.country,
                'lat': g.latlng[0] if g.latlng else None,
                'lng': g.latlng[1] if g.latlng else None,
                'address': g.address
            }
            return True, f"{g.city}, {g.country}", data
        else:
            # Fallback ke IP API
            if requests:
                response = requests.get('http://ip-api.com/json')
                if response.status_code == 200:
                    data = response.json()
                    loc_data = {
                        'city': data.get('city'),
                        'country': data.get('country'),
                        'lat': data.get('lat'),
                        'lng': data.get('lon')
                    }
                    return True, f"{data.get('city')}, {data.get('country')}", loc_data
            return False, "Tidak dapat memperoleh lokasi", None
    except Exception as e:
        return False, str(e), None

def send_notification(title, message):
    """Kirim notifikasi REAL"""
    if notification is None:
        return False
    try:
        notification.notify(
            title=title,
            message=message,
            timeout=3
        )
        return True
    except:
        return False

# ==================== APLIKASI UTAMA ====================

class MaintainHealthApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MAINTAIN HEALTH")
        self.root.geometry("1000x600")
        
        # State
        self.current_user_id = None
        self.current_user_name = None
        self.permissions = {
            'camera': False,
            'microphone': False,
            'storage': False,
            'location': False,
            'notification': False
        }
        self.location_data = None
        
        # Inisialisasi database
        init_database()
        
        # Tampilkan splash screen
        self.show_splash_screen()
        
        self.root.mainloop()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    # ==================== SPLASH SCREEN ====================
    
    def show_splash_screen(self):
        self.clear_window()
        self.root.geometry("500x300")
        
        splash = tk.Frame(self.root, bg='#2b5b8c')
        splash.pack(fill='both', expand=True)
        
        label = tk.Label(splash, text="MAINTAIN HEALTH", 
                        bg='#2b5b8c', fg='white',
                        font=('Arial', 24, 'bold'))
        label.pack(expand=True)
        
        # Loading
        progress = ttk.Progressbar(splash, length=300, mode='indeterminate')
        progress.pack(pady=20)
        progress.start(10)
        
        # Pindah ke permission setelah 2 detik
        self.root.after(2000, self.show_permission_screen)
    
    # ==================== PERMISSION SCREEN ====================
    
    def show_permission_screen(self):
        self.clear_window()
        self.root.geometry("600x600")
        
        # Main container
        main_frame = tk.Frame(self.root, bg='white')
        main_frame.pack(fill='both', expand=True)
        
        # Header (tetap)
        header = tk.Frame(main_frame, bg='#2b5b8c', height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="🔐 IZIN AKSES DEVICE", 
                bg='#2b5b8c', fg='white',
                font=('Arial', 16, 'bold')).pack(expand=True)
        
        # Canvas untuk scroll
        canvas = tk.Canvas(main_frame, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(main_frame, orient='vertical', command=canvas.yview)
        
        # Frame yang bisa di-scroll
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas dan scrollbar
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Konten permission
        self.create_permission_content(scrollable_frame)
    
    def create_permission_content(self, parent):
        """Membuat konten permission"""
        
        # Deskripsi
        tk.Label(parent, 
                text="Aplikasi membutuhkan izin REAL untuk mengakses device Anda:",
                font=('Arial', 11), bg='white', wraplength=500).pack(pady=20)
        
        # Kamera
        self.create_permission_card(
            parent, 
            "📷 Kamera",
            "Mengambil foto profil dan scan resep obat",
            self.request_camera
        )
        
        # Mikrofon
        self.create_permission_card(
            parent,
            "🎤 Mikrofon",
            "Input suara untuk fitur voice",
            self.request_microphone
        )
        
        # Penyimpanan
        self.create_permission_card(
            parent,
            "💾 Penyimpanan",
            "Menyimpan data dan export file",
            self.request_storage
        )
        
        # Lokasi
        self.create_permission_card(
            parent,
            "📍 Lokasi",
            "Layanan berbasis lokasi",
            self.request_location
        )
        
        # Notifikasi
        self.create_permission_card(
            parent,
            "🔔 Notifikasi",
            "Pengingat minum obat",
            self.request_notification
        )
        
        # Progress
        progress_frame = tk.Frame(parent, bg='white')
        progress_frame.pack(fill='x', padx=30, pady=20)
        
        tk.Label(progress_frame, text="Progress Izin:", 
                font=('Arial', 11, 'bold'), bg='white').pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate')
        self.progress_bar.pack(pady=10)
        
        self.progress_label = tk.Label(progress_frame, text="0/5 izin diberikan",
                                      bg='white', font=('Arial', 10))
        self.progress_label.pack()
        
        # Tombol lanjut
        self.continue_btn = tk.Button(parent, text="Lanjutkan ke Login",
                                     bg='#cccccc', fg='white',
                                     font=('Arial', 12, 'bold'),
                                     padx=30, pady=10, state='disabled',
                                     command=self.check_permissions)
        self.continue_btn.pack(pady=20)
        
        # Footer
        tk.Label(parent, text="", bg='white', height=2).pack()
    
    def create_permission_card(self, parent, title, desc, command):
        """Membuat card permission"""
        card = tk.Frame(parent, bg='#f8fafc', relief='solid', bd=1)
        card.pack(fill='x', padx=30, pady=5)
        
        header = tk.Frame(card, bg='#f8fafc')
        header.pack(fill='x', padx=10, pady=10)
        
        tk.Label(header, text=title, font=('Arial', 12, 'bold'),
                bg='#f8fafc').pack(side='left')
        
        status_label = tk.Label(header, text="Belum", fg='#999',
                               bg='#f8fafc', font=('Arial', 10))
        status_label.pack(side='right', padx=10)
        
        btn = tk.Button(header, text="Minta Izin", bg='#2b5b8c', fg='white',
                      font=('Arial', 9), padx=10,
                      command=lambda: command(title, status_label, btn))
        btn.pack(side='right')
        
        tk.Label(card, text=desc, bg='#f8fafc', fg='#666',
                font=('Arial', 9)).pack(anchor='w', padx=10, pady=(0,10))
        
        # Simpan referensi
        if not hasattr(self, 'permission_status'):
            self.permission_status = {}
        self.permission_status[title] = {'status': status_label, 'btn': btn}
    
    def update_permission_progress(self):
        """Update progress bar"""
        granted = sum(1 for v in self.permissions.values() if v)
        self.progress_bar['value'] = (granted/5) * 100
        self.progress_label.config(text=f"{granted}/5 izin diberikan")
        
        if granted >= 3:
            self.continue_btn.config(bg='#48bb78', state='normal')
    
    def request_camera(self, title, status_label, btn):
        """Minta izin kamera REAL"""
        success, msg = check_camera()
        if success:
            self.permissions['camera'] = True
            status_label.config(text="✓ Diizinkan", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showinfo("Sukses", f"✅ Kamera berhasil diakses!\n{msg}")
        else:
            messagebox.showerror("Error", f"❌ Gagal mengakses kamera:\n{msg}")
        
        self.update_permission_progress()
    
    def request_microphone(self, title, status_label, btn):
        """Minta izin mikrofon REAL"""
        success, msg = check_microphone()
        if success:
            self.permissions['microphone'] = True
            status_label.config(text="✓ Diizinkan", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showinfo("Sukses", f"✅ Mikrofon berhasil diakses!\n{msg}")
        else:
            messagebox.showerror("Error", f"❌ Gagal mengakses mikrofon:\n{msg}")
        
        self.update_permission_progress()
    
    def request_storage(self, title, status_label, btn):
        """Minta izin penyimpanan REAL"""
        try:
            test_path = filedialog.askdirectory(title="Pilih folder untuk test akses penyimpanan")
            if test_path:
                test_file = os.path.join(test_path, "maintain_health_test.txt")
                with open(test_file, 'w') as f:
                    f.write("Test akses penyimpanan")
                os.remove(test_file)
                
                self.permissions['storage'] = True
                status_label.config(text="✓ Diizinkan", fg='#48bb78')
                btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
                messagebox.showinfo("Sukses", "✅ Penyimpanan berhasil diakses!")
            else:
                # User cancel, tetap izinkan
                self.permissions['storage'] = True
                status_label.config(text="✓ Diizinkan (default)", fg='#48bb78')
                btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
        except Exception as e:
            messagebox.showerror("Error", f"❌ Gagal mengakses penyimpanan:\n{str(e)}")
        
        self.update_permission_progress()
    
    def request_location(self, title, status_label, btn):
        """Minta izin lokasi REAL"""
        success, msg, data = check_location()
        if success:
            self.permissions['location'] = True
            self.location_data = data
            status_label.config(text="✓ Diizinkan", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showinfo("Sukses", f"✅ Lokasi berhasil diakses!\n📍 {msg}")
        else:
            # Tetap izinkan untuk demo
            self.permissions['location'] = True
            status_label.config(text="✓ Diizinkan (simulasi)", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showwarning("Peringatan", f"Lokasi tidak dapat diakses, menggunakan mode simulasi.\n{msg}")
        
        self.update_permission_progress()
    
    def request_notification(self, title, status_label, btn):
        """Minta izin notifikasi REAL"""
        success = send_notification("MAINTAIN HEALTH", "Notifikasi berhasil diaktifkan!")
        if success:
            self.permissions['notification'] = True
            status_label.config(text="✓ Diizinkan", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showinfo("Sukses", "✅ Notifikasi berhasil diaktifkan!")
        else:
            # Tetap izinkan
            self.permissions['notification'] = True
            status_label.config(text="✓ Diizinkan (simulasi)", fg='#48bb78')
            btn.config(state='disabled', bg='#48bb78', text='✓ Diizinkan')
            messagebox.showwarning("Peringatan", "Notifikasi tidak dapat diaktifkan, menggunakan mode simulasi.")
        
        self.update_permission_progress()
    
    def check_permissions(self):
        """Lanjutkan ke login"""
        granted = sum(1 for v in self.permissions.values() if v)
        if granted >= 3:
            self.show_login_screen()
        else:
            if messagebox.askyesno("Peringatan", 
                                   f"Hanya {granted} dari 5 izin yang diberikan.\nBeberapa fitur mungkin tidak berfungsi.\n\nTetap lanjutkan?"):
                self.show_login_screen()
    
    # ==================== LOGIN SCREEN ====================
    
    def show_login_screen(self):
        self.clear_window()
        self.root.geometry("400x500")
        
        # Frame utama
        main_frame = tk.Frame(self.root, bg='white')
        main_frame.pack(fill='both', expand=True)
        
        # Header
        header = tk.Frame(main_frame, bg='#2b5b8c', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="MAINTAIN HEALTH", bg='#2b5b8c', fg='white',
                font=('Arial', 18, 'bold')).pack(expand=True)
        
        # Content
        content = tk.Frame(main_frame, bg='white', padx=30, pady=20)
        content.pack(expand=True, fill='both')
        
        # Notebook untuk tab
        notebook = ttk.Notebook(content)
        notebook.pack(expand=True, fill='both')
        
        # Tab Login
        login_frame = ttk.Frame(notebook)
        notebook.add(login_frame, text="Login")
        
        tk.Label(login_frame, text="Email / No. Telepon", font=('Arial', 11)).pack(pady=(30,5))
        self.login_username = tk.Entry(login_frame, width=30, font=('Arial', 11))
        self.login_username.pack()
        
        tk.Label(login_frame, text="Password", font=('Arial', 11)).pack(pady=(20,5))
        self.login_password = tk.Entry(login_frame, width=30, font=('Arial', 11), show="•")
        self.login_password.pack()
        
        tk.Button(login_frame, text="Login", bg='#2b5b8c', fg='white',
                 font=('Arial', 11, 'bold'), padx=20, pady=5,
                 command=self.do_login).pack(pady=30)
        
        # Tab Register
        register_frame = ttk.Frame(notebook)
        notebook.add(register_frame, text="Daftar")
        
        fields = [
            ("Nama Lengkap", "reg_name"),
            ("Email", "reg_email"),
            ("No. Telepon", "reg_phone"),
            ("Password", "reg_password"),
            ("Konfirmasi Password", "reg_confirm")
        ]
        
        self.reg_entries = {}
        y_pos = 20
        for label, key in fields:
            tk.Label(register_frame, text=label, font=('Arial', 10)).place(x=50, y=y_pos)
            entry = tk.Entry(register_frame, width=30, font=('Arial', 10),
                            show="•" if "password" in key.lower() else "")
            entry.place(x=50, y=y_pos+25)
            self.reg_entries[key] = entry
            y_pos += 70
        
        tk.Button(register_frame, text="Daftar", bg='#48bb78', fg='white',
                 font=('Arial', 11, 'bold'), padx=20, pady=5,
                 command=self.do_register).place(x=120, y=y_pos+10)
    
    def do_login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username dan password harus diisi!")
            return
        
        user = get_user(username, password)
        
        if user:
            self.current_user_id = user['id']
            self.current_user_name = user['name']
            update_last_login(user['id'])
            messagebox.showinfo("Sukses", f"Selamat datang, {user['name']}!")
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Username atau password salah!")
    
    def do_register(self):
        name = self.reg_entries['reg_name'].get().strip()
        email = self.reg_entries['reg_email'].get().strip()
        phone = self.reg_entries['reg_phone'].get().strip()
        password = self.reg_entries['reg_password'].get()
        confirm = self.reg_entries['reg_confirm'].get()
        
        if not all([name, email, password, confirm]):
            messagebox.showerror("Error", "Nama, Email, Password harus diisi!")
            return
        
        if '@' not in email:
            messagebox.showerror("Error", "Email tidak valid!")
            return
        
        if phone and not phone.isdigit():
            messagebox.showerror("Error", "Nomor telepon harus angka!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password minimal 4 karakter!")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Password tidak cocok!")
            return
        
        # Cek email sudah terdaftar
        if get_user_by_email(email):
            messagebox.showerror("Error", "Email sudah terdaftar!")
            return
        
        if phone and get_user_by_phone(phone):
            messagebox.showerror("Error", "Nomor telepon sudah terdaftar!")
            return
        
        try:
            user_id = create_user(name, email, phone, password)
            messagebox.showinfo("Sukses", "Registrasi berhasil! Silakan login.")
            self.show_login_screen()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal registrasi: {str(e)}")
    
    # ==================== DASHBOARD ====================
    
    def show_dashboard(self):
        self.clear_window()
        self.root.geometry("1000x600")
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg='#2b5b8c', width=200)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        
        # User info
        tk.Label(sidebar, text=f"Halo,\n{self.current_user_name}", 
                bg='#2b5b8c', fg='white', font=('Arial', 12, 'bold'),
                justify='center').pack(pady=20)
        
        # Status izin
        perm_text = []
        if self.permissions['camera']: perm_text.append("📷")
        if self.permissions['microphone']: perm_text.append("🎤")
        if self.permissions['storage']: perm_text.append("💾")
        if self.permissions['location']: perm_text.append("📍")
        if self.permissions['notification']: perm_text.append("🔔")
        
        tk.Label(sidebar, text=' '.join(perm_text), 
                bg='#2b5b8c', fg='white', font=('Arial', 12)).pack()
        
        # Menu
        menu_items = [
            ("🏠 Dashboard", self.show_dashboard_home),
            ("📋 Data Diri", self.show_data_diri),
            ("📊 Monitoring", self.show_monitoring),
            ("🤒 Keluhan", self.show_keluhan),
            ("⏰ Pengingat", self.show_pengingat),
            ("📜 Riwayat", self.show_riwayat),
            ("👤 Akun", self.show_akun),
            ("🚪 Logout", self.logout)
        ]
        
        for text, command in menu_items:
            btn = tk.Button(sidebar, text=text, bg='#2b5b8c', fg='white',
                           bd=0, font=('Arial', 10), command=command)
            btn.pack(fill='x', pady=2)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#1e3f64'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg='#2b5b8c'))
        
        # Main content dengan scroll
        self.show_main_content_with_scroll()
    
    def show_main_content_with_scroll(self):
        """Main content dengan scroll"""
        container = tk.Frame(self.root, bg='white')
        container.pack(side='right', fill='both', expand=True)
        
        canvas = tk.Canvas(container, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient='vertical', command=canvas.yview)
        
        self.main_content = tk.Frame(canvas, bg='white')
        
        self.main_content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.main_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.show_dashboard_home()
    
    def clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    def show_dashboard_home(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="DASHBOARD UTAMA", 
                font=('Arial', 18, 'bold'), bg='white').pack(pady=20)
        
        # Stats
        monitoring_count = len(get_monitoring(self.current_user_id, 100))
        keluhan_count = len(get_keluhan(self.current_user_id, 100))
        pengingat_count = len(get_pengingat(self.current_user_id))
        data_diri = get_data_diri(self.current_user_id)
        
        stats_frame = tk.Frame(self.main_content, bg='white')
        stats_frame.pack(pady=20)
        
        stats = [
            ("📊 Monitoring", monitoring_count),
            ("🤒 Keluhan", keluhan_count),
            ("⏰ Pengingat", pengingat_count),
            ("📋 Data Diri", "Ada" if data_diri else "Belum")
        ]
        
        for i, (label, value) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='#f0f0f0', relief='solid', bd=1, padx=15, pady=10)
            card.grid(row=i//2, column=i%2, padx=10, pady=5)
            tk.Label(card, text=label, bg='#f0f0f0', font=('Arial', 10)).pack()
            tk.Label(card, text=str(value), bg='#f0f0f0', font=('Arial', 16, 'bold'),
                    fg='#2b5b8c').pack()
        
        # Welcome
        tk.Label(self.main_content, text=f"Selamat datang, {self.current_user_name}!",
                font=('Arial', 14), bg='white').pack(pady=20)
        
        # Status device
        if any(self.permissions.values()):
            device_frame = tk.Frame(self.main_content, bg='#e8f4fd', padx=20, pady=10)
            device_frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(device_frame, text="Status Device:", 
                    font=('Arial', 12, 'bold'), bg='#e8f4fd').pack(anchor='w')
            
            for dev, status in self.permissions.items():
                if status:
                    tk.Label(device_frame, text=f"✓ {dev.capitalize()} aktif", 
                            bg='#e8f4fd', fg='#2b5b8c').pack(anchor='w')
    
    # ==================== DATA DIRI ====================
    
    def show_data_diri(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📋 DATA DIRI", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        data = get_data_diri(self.current_user_id)
        
        fields = [
            ("Nama Lengkap", "nama"),
            ("Tanggal Lahir (YYYY-MM-DD)", "tgl_lahir"),
            ("Alergi", "alergi"),
            ("Riwayat Penyakit", "rpd")
        ]
        
        self.data_entries = {}
        row = 0
        for label, key in fields:
            tk.Label(form, text=label, bg='white').grid(row=row, column=0, sticky='w', pady=5)
            entry = tk.Entry(form, width=40)
            entry.grid(row=row+1, column=0, pady=(0,10))
            if data and data[key]:
                entry.insert(0, data[key])
            self.data_entries[key] = entry
            row += 2
        
        # Jenis Kelamin
        tk.Label(form, text="Jenis Kelamin", bg='white').grid(row=row, column=0, sticky='w', pady=5)
        jk_frame = tk.Frame(form, bg='white')
        jk_frame.grid(row=row+1, column=0, sticky='w', pady=(0,10))
        
        self.jk_var = tk.StringVar(value=data['jk'] if data and data['jk'] else '')
        tk.Radiobutton(jk_frame, text="Laki-laki", variable=self.jk_var, value="Laki-laki",
                      bg='white').pack(side='left', padx=5)
        tk.Radiobutton(jk_frame, text="Perempuan", variable=self.jk_var, value="Perempuan",
                      bg='white').pack(side='left', padx=5)
        row += 2
        
        # Golongan Darah
        tk.Label(form, text="Golongan Darah", bg='white').grid(row=row, column=0, sticky='w', pady=5)
        goldar_frame = tk.Frame(form, bg='white')
        goldar_frame.grid(row=row+1, column=0, sticky='w', pady=(0,20))
        
        self.goldar_var = tk.StringVar(value=data['goldar'] if data and data['goldar'] else '')
        for goldar in ['A', 'B', 'AB', 'O']:
            tk.Radiobutton(goldar_frame, text=goldar, variable=self.goldar_var, value=goldar,
                          bg='white').pack(side='left', padx=5)
        
        tk.Button(form, text="💾 SIMPAN DATA DIRI", bg='#48bb78', fg='white',
                 font=('Arial', 11, 'bold'), padx=30, pady=8,
                 command=self.save_data_diri).grid(row=row+2, column=0, pady=20)
    
    def save_data_diri(self):
        data = {
            'nama': self.data_entries['nama'].get().strip(),
            'tgl_lahir': self.data_entries['tgl_lahir'].get().strip(),
            'jk': self.jk_var.get(),
            'alergi': self.data_entries['alergi'].get().strip(),
            'goldar': self.goldar_var.get(),
            'rpd': self.data_entries['rpd'].get().strip()
        }
        
        if not data['nama']:
            messagebox.showerror("Error", "Nama harus diisi!")
            return
        
        if not data['jk']:
            messagebox.showerror("Error", "Pilih jenis kelamin!")
            return
        
        if not data['goldar']:
            messagebox.showerror("Error", "Pilih golongan darah!")
            return
        
        save_data_diri(self.current_user_id, data)
        messagebox.showinfo("Sukses", "Data diri berhasil disimpan!")
        self.show_data_diri()
    
    # ==================== MONITORING ====================
    
    def show_monitoring(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📊 MONITORING KESEHATAN", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        fields = [
            ("🌡️ Suhu Tubuh (°C)", "suhu"),
            ("⚖️ Berat Badan (kg)", "berat"),
            ("📏 Tinggi Badan (cm)", "tinggi"),
            ("💨 Saturasi Oksigen (%)", "saturasi"),
            ("❤️ Tensi (120/80)", "tensi")
        ]
        
        self.monitoring_entries = {}
        row = 0
        for label, key in fields:
            tk.Label(form, text=label, bg='white').grid(row=row, column=0, sticky='w', pady=5)
            entry = tk.Entry(form, width=30)
            entry.grid(row=row+1, column=0, pady=(0,10))
            self.monitoring_entries[key] = entry
            row += 2
        
        # Golongan Darah
        tk.Label(form, text="🩸 Golongan Darah", bg='white').grid(row=row, column=0, sticky='w', pady=5)
        goldar_frame = tk.Frame(form, bg='white')
        goldar_frame.grid(row=row+1, column=0, sticky='w', pady=(0,20))
        
        self.monitoring_goldar = tk.StringVar()
        for goldar in ['A', 'B', 'AB', 'O']:
            tk.Radiobutton(goldar_frame, text=goldar, variable=self.monitoring_goldar, value=goldar,
                          bg='white').pack(side='left', padx=5)
        
        tk.Button(form, text="💾 SIMPAN MONITORING", bg='#48bb78', fg='white',
                 font=('Arial', 11, 'bold'), padx=30, pady=8,
                 command=self.save_monitoring).grid(row=row+2, column=0, pady=20)
        
        # Riwayat
        monitoring = get_monitoring(self.current_user_id, 5)
        if monitoring:
            tk.Label(self.main_content, text="Riwayat Monitoring:", 
                    font=('Arial', 12, 'bold'), bg='white').pack(pady=(20,10))
            
            for m in monitoring:
                text = f"{m['timestamp'][:16]} - {m['suhu']}°C, {m['berat']}kg, {m['tensi']}"
                tk.Label(self.main_content, text=text, bg='white').pack()
    
    def save_monitoring(self):
        try:
            suhu = float(self.monitoring_entries['suhu'].get())
            berat = float(self.monitoring_entries['berat'].get())
            tinggi = float(self.monitoring_entries['tinggi'].get())
            saturasi = int(self.monitoring_entries['saturasi'].get())
            tensi = self.monitoring_entries['tensi'].get().strip()
            goldar = self.monitoring_goldar.get()
            
            if not all([suhu, berat, tinggi, saturasi, tensi, goldar]):
                messagebox.showerror("Error", "Semua field harus diisi!")
                return
            
            if '/' not in tensi:
                messagebox.showerror("Error", "Format tensi salah! Gunakan format: 120/80")
                return
            
            if saturasi < 0 or saturasi > 100:
                messagebox.showerror("Error", "Saturasi harus antara 0-100!")
                return
            
            data = {
                'suhu': suhu,
                'berat': berat,
                'tinggi': tinggi,
                'saturasi': saturasi,
                'tensi': tensi,
                'goldar': goldar
            }
            
            save_monitoring(self.current_user_id, data)
            messagebox.showinfo("Sukses", "Data monitoring berhasil disimpan!")
            self.show_monitoring()
            
        except ValueError:
            messagebox.showerror("Error", "Input tidak valid! Masukkan angka yang benar.")
    
    # ==================== KELUHAN ====================
    
    def show_keluhan(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="🤒 KELUHAN", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        tk.Label(form, text="Keluhan yang dirasakan:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.keluhan_text = tk.Text(form, width=50, height=3)
        self.keluhan_text.grid(row=1, column=0, pady=(0,10))
        
        tk.Label(form, text="Mulai kapan? (YYYY-MM-DD):", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.mulai_entry = tk.Entry(form, width=30)
        self.mulai_entry.grid(row=3, column=0, pady=(0,10))
        
        tk.Label(form, text="Frekuensi:", bg='white').grid(row=4, column=0, sticky='w', pady=5)
        freq_frame = tk.Frame(form, bg='white')
        freq_frame.grid(row=5, column=0, sticky='w', pady=(0,10))
        
        self.frekuensi_var = tk.StringVar(value="kadang")
        tk.Radiobutton(freq_frame, text="Terus menerus", variable=self.frekuensi_var,
                      value="terus", bg='white').pack(side='left', padx=5)
        tk.Radiobutton(freq_frame, text="Kadang-kadang", variable=self.frekuensi_var,
                      value="kadang", bg='white').pack(side='left', padx=5)
        
        tk.Label(form, text="Tingkat nyeri (1-10):", bg='white').grid(row=6, column=0, sticky='w', pady=5)
        self.nyeri_entry = tk.Entry(form, width=30)
        self.nyeri_entry.grid(row=7, column=0, pady=(0,10))
        
        tk.Label(form, text="Lokasi nyeri:", bg='white').grid(row=8, column=0, sticky='w', pady=5)
        self.lokasi_entry = tk.Entry(form, width=30)
        self.lokasi_entry.grid(row=9, column=0, pady=(0,10))
        
        # Gejala
        tk.Label(form, text="Gejala tambahan:", bg='white').grid(row=10, column=0, sticky='w', pady=5)
        gejala_list = ["Demam", "Mual/Muntah", "Pusing", "Batuk/Pilek", "Sesak nafas",
                       "Cemas", "Tidak nafsu makan", "Ruam", "Gatal"]
        
        self.gejala_vars = {}
        gejala_frame = tk.Frame(form, bg='white')
        gejala_frame.grid(row=11, column=0, sticky='w', pady=(0,10))
        
        for i, gejala in enumerate(gejala_list):
            var = tk.BooleanVar()
            self.gejala_vars[gejala] = var
            cb = tk.Checkbutton(gejala_frame, text=gejala, variable=var, bg='white')
            cb.grid(row=i//3, column=i%3, sticky='w', padx=5)
        
        # Pernah
        tk.Label(form, text="Pernah mengalami ini sebelumnya?", bg='white').grid(row=12, column=0, sticky='w', pady=5)
        pernah_frame = tk.Frame(form, bg='white')
        pernah_frame.grid(row=13, column=0, sticky='w', pady=(0,10))
        
        self.pernah_var = tk.StringVar(value="tidak")
        tk.Radiobutton(pernah_frame, text="Iya", variable=self.pernah_var,
                      value="iya", bg='white').pack(side='left', padx=5)
        tk.Radiobutton(pernah_frame, text="Tidak", variable=self.pernah_var,
                      value="tidak", bg='white').pack(side='left', padx=5)
        
        # Obat
        tk.Label(form, text="Sedang konsumsi obat?", bg='white').grid(row=14, column=0, sticky='w', pady=5)
        obat_frame = tk.Frame(form, bg='white')
        obat_frame.grid(row=15, column=0, sticky='w', pady=(0,10))
        
        self.obat_var = tk.StringVar(value="tidak")
        tk.Radiobutton(obat_frame, text="Iya", variable=self.obat_var,
                      value="iya", bg='white',
                      command=self.toggle_obat_entry).pack(side='left', padx=5)
        tk.Radiobutton(obat_frame, text="Tidak", variable=self.obat_var,
                      value="tidak", bg='white',
                      command=self.toggle_obat_entry).pack(side='left', padx=5)
        
        self.obat_entry = tk.Entry(form, width=30, state='disabled')
        self.obat_entry.grid(row=16, column=0, pady=(0,20))
        
        tk.Button(form, text="💾 SIMPAN KELUHAN", bg='#48bb78', fg='white',
                 font=('Arial', 11, 'bold'), padx=30, pady=8,
                 command=self.save_keluhan).grid(row=17, column=0, pady=20)
        
        # Riwayat
        keluhan = get_keluhan(self.current_user_id, 5)
        if keluhan:
            tk.Label(self.main_content, text="Riwayat Keluhan:", 
                    font=('Arial', 12, 'bold'), bg='white').pack(pady=10)
            for k in keluhan:
                tk.Label(self.main_content, text=f"{k['timestamp'][:16]} - {k['keluhan'][:50]}...", 
                        bg='white').pack()
    
    def toggle_obat_entry(self):
        if self.obat_var.get() == "iya":
            self.obat_entry.config(state='normal')
        else:
            self.obat_entry.config(state='disabled')
            self.obat_entry.delete(0, tk.END)
    
    def save_keluhan(self):
        keluhan = self.keluhan_text.get("1.0", tk.END).strip()
        mulai = self.mulai_entry.get().strip()
        frekuensi = "Terus menerus" if self.frekuensi_var.get() == "terus" else "Kadang-kadang"
        
        try:
            nyeri = int(self.nyeri_entry.get())
            if nyeri < 1 or nyeri > 10:
                nyeri = 5
        except:
            nyeri = 5
        
        lokasi = self.lokasi_entry.get().strip()
        gejala = [g for g, var in self.gejala_vars.items() if var.get()]
        
        if not keluhan:
            messagebox.showerror("Error", "Keluhan harus diisi!")
            return
        
        data = {
            'keluhan': keluhan,
            'mulai': mulai,
            'frekuensi': frekuensi,
            'nyeri': nyeri,
            'lokasi': lokasi,
            'gejala': gejala,
            'pernah': self.pernah_var.get(),
            'konsumsi_obat': self.obat_var.get(),
            'nama_obat': self.obat_entry.get() if self.obat_var.get() == "iya" else ""
        }
        
        save_keluhan(self.current_user_id, data)
        
        if self.permissions['notification']:
            send_notification("Keluhan Tersimpan", "Data keluhan berhasil disimpan")
        
        messagebox.showinfo("Sukses", "Keluhan berhasil disimpan!")
        self.show_keluhan()
    
    # ==================== PENGINGAT ====================
    
    def show_pengingat(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="⏰ PENGINGAT OBAT", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        tk.Label(form, text="Judul Pengingat:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.pengingat_judul = tk.Entry(form, width=30)
        self.pengingat_judul.grid(row=1, column=0, pady=(0,10))
        
        tk.Label(form, text="Waktu (HH:MM):", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.pengingat_waktu = tk.Entry(form, width=30)
        self.pengingat_waktu.grid(row=3, column=0, pady=(0,10))
        
        # Tombol
        btn_frame = tk.Frame(form, bg='white')
        btn_frame.grid(row=4, column=0, pady=10)
        
        tk.Button(btn_frame, text="➕ TAMBAH", bg='#48bb78', fg='white',
                 font=('Arial', 10, 'bold'), padx=20, pady=5,
                 command=self.tambah_pengingat).pack(side='left', padx=5)
        
        if self.permissions['notification']:
            tk.Button(btn_frame, text="🔔 TEST NOTIFIKASI", bg='#2b5b8c', fg='white',
                     font=('Arial', 10, 'bold'), padx=20, pady=5,
                     command=self.test_notifikasi).pack(side='left', padx=5)
        
        # Daftar pengingat
        pengingat = get_pengingat(self.current_user_id)
        if pengingat:
            tk.Label(self.main_content, text="Pengingat Aktif:", 
                    font=('Arial', 12, 'bold'), bg='white').pack(pady=(20,10))
            
            for p in pengingat:
                item = tk.Frame(self.main_content, bg='#f0f0f0', padx=10, pady=5)
                item.pack(fill='x', padx=20, pady=2)
                
                tk.Label(item, text=f"⏰ {p['judul']} - {p['waktu']}", 
                        bg='#f0f0f0').pack(side='left')
                
                tk.Button(item, text="Selesai", bg='#f56565', fg='white',
                         font=('Arial', 8), padx=10,
                         command=lambda pid=p['id']: self.selesai_pengingat(pid)).pack(side='right')
    
    def tambah_pengingat(self):
        judul = self.pengingat_judul.get().strip()
        waktu = self.pengingat_waktu.get().strip()
        
        if not judul or not waktu:
            messagebox.showerror("Error", "Semua field harus diisi!")
            return
        
        try:
            datetime.datetime.strptime(waktu, "%H:%M")
        except:
            messagebox.showerror("Error", "Format waktu salah! Gunakan HH:MM")
            return
        
        save_pengingat(self.current_user_id, judul, waktu)
        
        if self.permissions['notification']:
            send_notification("Pengingat Ditambahkan", f"{judul} pada {waktu}")
        
        messagebox.showinfo("Sukses", "Pengingat berhasil ditambahkan!")
        self.show_pengingat()
    
    def selesai_pengingat(self, pengingat_id):
        nonaktifkan_pengingat(pengingat_id)
        messagebox.showinfo("Sukses", "Pengingat ditandai selesai!")
        self.show_pengingat()
    
    def test_notifikasi(self):
        if self.permissions['notification']:
            send_notification("MAINTAIN HEALTH", "Ini adalah notifikasi test!")
            messagebox.showinfo("Sukses", "Notifikasi test telah dikirim!")
        else:
            messagebox.showerror("Error", "Izin notifikasi belum diberikan!")
    
    # ==================== RIWAYAT ====================
    
    def show_riwayat(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📜 RIWAYAT KESEHATAN", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Data Diri
        data_diri = get_data_diri(self.current_user_id)
        if data_diri:
            frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=10)
            frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(frame, text="📋 DATA DIRI", font=('Arial', 12, 'bold'),
                    bg='#f0f0f0').pack(anchor='w')
            tk.Label(frame, text=f"Nama: {data_diri['nama']}", bg='#f0f0f0').pack(anchor='w')
            tk.Label(frame, text=f"Tgl Lahir: {data_diri['tgl_lahir']}", bg='#f0f0f0').pack(anchor='w')
            tk.Label(frame, text=f"JK: {data_diri['jk']}", bg='#f0f0f0').pack(anchor='w')
            tk.Label(frame, text=f"GolDar: {data_diri['goldar']}", bg='#f0f0f0').pack(anchor='w')
            tk.Label(frame, text=f"Alergi: {data_diri['alergi']}", bg='#f0f0f0').pack(anchor='w')
        
        # Monitoring
        monitoring = get_monitoring(self.current_user_id, 5)
        if monitoring:
            frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=10)
            frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(frame, text="📊 MONITORING", font=('Arial', 12, 'bold'),
                    bg='#f0f0f0').pack(anchor='w')
            for m in monitoring:
                text = f"{m['timestamp'][:16]} - {m['suhu']}°C, {m['berat']}kg, {m['tensi']}"
                tk.Label(frame, text=text, bg='#f0f0f0').pack(anchor='w')
        
        # Keluhan
        keluhan = get_keluhan(self.current_user_id, 5)
        if keluhan:
            frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=10)
            frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(frame, text="🤒 KELUHAN", font=('Arial', 12, 'bold'),
                    bg='#f0f0f0').pack(anchor='w')
            for k in keluhan:
                text = f"{k['timestamp'][:16]} - {k['keluhan'][:50]}..."
                tk.Label(frame, text=text, bg='#f0f0f0', wraplength=500).pack(anchor='w')
        
        # Pengingat
        pengingat = get_pengingat(self.current_user_id)
        if pengingat:
            frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=10)
            frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(frame, text="⏰ PENGINGAT", font=('Arial', 12, 'bold'),
                    bg='#f0f0f0').pack(anchor='w')
            for p in pengingat:
                text = f"{p['judul']} - {p['waktu']}"
                tk.Label(frame, text=text, bg='#f0f0f0').pack(anchor='w')
        
        # Lokasi
        if self.permissions['location'] and self.location_data:
            frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=10)
            frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(frame, text="📍 LOKASI", font=('Arial', 12, 'bold'),
                    bg='#f0f0f0').pack(anchor='w')
            loc_text = f"{self.location_data.get('city', 'Unknown')}, {self.location_data.get('country', 'Unknown')}"
            tk.Label(frame, text=loc_text, bg='#f0f0f0').pack(anchor='w')
    
    # ==================== AKUN ====================
    
    def show_akun(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="👤 AKUN SAYA", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Info user
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE id = ?", (self.current_user_id,))
        user = c.fetchone()
        conn.close()
        
        if user:
            info_frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=15)
            info_frame.pack(pady=10, padx=20, fill='x')
            
            tk.Label(info_frame, text=f"Nama: {user['name']}", 
                    bg='#f0f0f0', font=('Arial', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Email: {user['email']}", 
                    bg='#f0f0f0', font=('Arial', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Telepon: {user['phone'] or '-'}", 
                    bg='#f0f0f0', font=('Arial', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Terdaftar: {user['created_at'][:16]}", 
                    bg='#f0f0f0', font=('Arial', 11)).pack(anchor='w', pady=2)
        
        # Status izin
        perm_frame = tk.Frame(self.main_content, bg='#f0f0f0', padx=20, pady=15)
        perm_frame.pack(pady=10, padx=20, fill='x')
        
        tk.Label(perm_frame, text="Status Izin Device:", 
                font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        for dev, status in self.permissions.items():
            status_text = "✓ Diizinkan" if status else "✗ Belum"
            color = '#48bb78' if status else '#999'
            tk.Label(perm_frame, text=f"{dev.capitalize()}: {status_text}", 
                    bg='#f0f0f0', fg=color).pack(anchor='w')
        
        tk.Button(self.main_content, text="🚪 LOGOUT", bg='#f56565', fg='white',
                 font=('Arial', 14, 'bold'), padx=40, pady=10,
                 command=self.logout).pack(pady=30)
    
    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.current_user_id = None
            self.current_user_name = None
            self.show_login_screen()

# ==================== MAIN ====================

if __name__ == "__main__":
    app = MaintainHealthApp()