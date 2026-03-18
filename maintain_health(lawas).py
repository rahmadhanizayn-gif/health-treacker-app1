"""
APLIKASI MAINTAIN HEALTH - VERSION GUI
Dengan tampilan窗口 dan tombol-tombol
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import datetime
import os
import json
from contextlib import closing

# ==================== KONFIGURASI DATABASE ====================
DB_FILE = 'maintain_health.db'

def init_database():
    """Inisialisasi database dan tabel"""
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )''')
        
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
        
        c.execute('''CREATE TABLE IF NOT EXISTS pengingat_obat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            jumlah INTEGER,
            dosis TEXT,
            bentuk TEXT,
            frekuensi TEXT,
            aturan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        
        conn.commit()

# ==================== FUNGSI DATABASE ====================

def get_user_by_email(email):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email = ?", (email,))
        return c.fetchone()

def get_user_by_phone(phone):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE phone = ?", (phone,))
        return c.fetchone()

def create_user(name, email, phone, password):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO users (name, email, phone, password, created_at, last_login)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, phone, password, datetime.datetime.now(), datetime.datetime.now()))
        conn.commit()
        return c.lastrowid

def update_last_login(user_id):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET last_login = ? WHERE id = ?", 
                 (datetime.datetime.now(), user_id))
        conn.commit()

def save_data_diri(user_id, data):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM data_diri WHERE user_id = ?", (user_id,))
        c.execute('''
            INSERT INTO data_diri (user_id, nama, tgl_lahir, jk, alergi, goldar, rpd)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, data['nama'], data['tgl_lahir'], data['jk'], 
              data['alergi'], data['goldar'], data['rpd']))
        conn.commit()

def get_data_diri(user_id):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM data_diri WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        return c.fetchone()

def save_monitoring(user_id, data):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO monitoring (user_id, suhu, berat, tinggi, saturasi, tensi, goldar)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, data['suhu'], data['berat'], data['tinggi'], 
              data['saturasi'], data['tensi'], data['goldar']))
        conn.commit()

def get_monitoring(user_id, limit=10):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('''
            SELECT * FROM monitoring 
            WHERE user_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (user_id, limit))
        return c.fetchall()

def save_keluhan(user_id, data):
    with closing(sqlite3.connect(DB_FILE)) as conn:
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

def get_keluhan(user_id, limit=10):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('''
            SELECT * FROM keluhan 
            WHERE user_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (user_id, limit))
        return c.fetchall()

def save_pengingat(user_id, data):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO pengingat_obat (user_id, jumlah, dosis, bentuk, frekuensi, aturan)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, data['jumlah'], data['dosis'], data['bentuk'],
              data['frekuensi'], data['aturan']))
        conn.commit()

def get_pengingat(user_id):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('''
            SELECT * FROM pengingat_obat 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
        return c.fetchall()

# ==================== FUNGSI PDF ====================

def export_to_pdf(user_id, user_name, save_path):
    """Export riwayat kesehatan ke PDF"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        
        doc = SimpleDocTemplate(save_path, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        story.append(Paragraph("RIWAYAT KESEHATAN", styles['Heading1']))
        story.append(Paragraph(f"Nama: {user_name}", styles['Heading2']))
        story.append(Paragraph(f"Tanggal: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Data Diri
        data_diri = get_data_diri(user_id)
        if data_diri:
            story.append(Paragraph("DATA DIRI", styles['Heading2']))
            data = [
                ["Nama Lengkap", data_diri['nama'] or '-'],
                ["Tanggal Lahir", data_diri['tgl_lahir'] or '-'],
                ["Jenis Kelamin", data_diri['jk'] or '-'],
                ["Alergi", data_diri['alergi'] or '-'],
                ["Golongan Darah", data_diri['goldar'] or '-'],
                ["Riwayat Penyakit", data_diri['rpd'] or '-']
            ]
            table = Table(data, colWidths=[150, 300])
            table.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,0), (-1,-1), 10),
                ('GRID', (0,0), (-1,-1), 1, colors.grey),
                ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
            ]))
            story.append(table)
            story.append(Spacer(1, 0.2*inch))
        
        # Monitoring
        monitoring = get_monitoring(user_id, 5)
        if monitoring:
            story.append(Paragraph("DATA MONITORING", styles['Heading2']))
            data = [["Tanggal", "Suhu", "Berat", "Tinggi", "Saturasi", "Tensi", "Goldar"]]
            for m in monitoring:
                data.append([
                    m['timestamp'][:16],
                    f"{m['suhu']}°C",
                    f"{m['berat']} kg",
                    f"{m['tinggi']} cm",
                    f"{m['saturasi']}%",
                    m['tensi'],
                    m['goldar']
                ])
            table = Table(data)
            table.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('GRID', (0,0), (-1,-1), 1, colors.grey),
                ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                ('ALIGN', (1,1), (-1,-1), 'CENTER'),
            ]))
            story.append(table)
            story.append(Spacer(1, 0.2*inch))
        
        # Keluhan
        keluhan = get_keluhan(user_id, 5)
        if keluhan:
            story.append(Paragraph("RIWAYAT KELUHAN", styles['Heading2']))
            for k in keluhan:
                gejala = json.loads(k['gejala']) if k['gejala'] else []
                data = [
                    ["Tanggal", k['timestamp'][:16]],
                    ["Keluhan", k['keluhan']],
                    ["Mulai", k['mulai'] or '-'],
                    ["Frekuensi", k['frekuensi']],
                    ["Nyeri", f"{k['nyeri']}/10"],
                    ["Lokasi", k['lokasi'] or '-'],
                    ["Gejala", ', '.join(gejala)],
                    ["Konsumsi Obat", k['konsumsi_obat']],
                    ["Nama Obat", k['nama_obat'] or '-']
                ]
                table = Table(data, colWidths=[100, 350])
                table.setStyle(TableStyle([
                    ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                    ('FONTSIZE', (0,0), (-1,-1), 9),
                    ('GRID', (0,0), (-1,-1), 1, colors.grey),
                    ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
                ]))
                story.append(table)
                story.append(Spacer(1, 0.1*inch))
        
        # Pengingat
        pengingat = get_pengingat(user_id)
        if pengingat:
            story.append(Paragraph("PENGINGAT OBAT", styles['Heading2']))
            data = [["Dosis", "Bentuk", "Frekuensi", "Aturan", "Jumlah"]]
            for p in pengingat:
                data.append([
                    p['dosis'],
                    p['bentuk'],
                    p['frekuensi'],
                    p['aturan'],
                    str(p['jumlah'])
                ])
            table = Table(data)
            table.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('GRID', (0,0), (-1,-1), 1, colors.grey),
                ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ]))
            story.append(table)
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("-- Dokumen ini digenerate oleh MAINTAIN HEALTH --", styles['Italic']))
        
        doc.build(story)
        return True
        
    except Exception as e:
        print(f"Error PDF: {e}")
        return False

# ==================== MAIN APPLICATION ====================

class MaintainHealthApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MAINTAIN HEALTH")
        self.root.geometry("900x600")
        self.current_user_id = None
        self.current_user_name = None
        
        # Inisialisasi database
        init_database()
        
        # Tampilkan splash screen
        self.show_splash_screen()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_splash_screen(self):
        self.clear_window()
        self.root.geometry("500x300")
        
        # Frame splash
        splash = tk.Frame(self.root, bg='#667eea')
        splash.pack(fill="both", expand=True)
        
        tk.Label(splash, text="MAINTAIN", font=('Helvetica', 32, 'bold'),
                bg='#667eea', fg='white').pack(pady=(80,0))
        tk.Label(splash, text="HEALTH", font=('Helvetica', 40, 'bold'),
                bg='#667eea', fg='white').pack()
        
        # Progress bar
        progress = ttk.Progressbar(splash, length=300, mode='indeterminate')
        progress.pack(pady=40)
        progress.start(10)
        
        # Pindah ke permission setelah 2 detik
        self.root.after(2000, self.show_permission_screen)
    
    def show_permission_screen(self):
        self.clear_window()
        self.root.geometry("500x400")
        
        tk.Label(self.root, text="IZIN APLIKASI", font=('Helvetica', 18, 'bold')).pack(pady=20)
        
        permissions = [
            "📍 Lokasi - Untuk layanan berbasis lokasi",
            "🔔 Notifikasi - Untuk pengingat obat",
            "📷 Kamera - Untuk mengambil foto",
            "🎤 Mikrofon - Untuk input suara",
            "💾 Penyimpanan - Untuk menyimpan data"
        ]
        
        self.permission_vars = []
        for perm in permissions:
            var = tk.BooleanVar()
            cb = tk.Checkbutton(self.root, text=perm, variable=var)
            cb.pack(anchor='w', padx=50, pady=5)
            self.permission_vars.append(var)
        
        tk.Button(self.root, text="Lanjutkan", command=self.check_permissions,
                 bg='#48bb78', fg='white', font=('Helvetica', 12),
                 padx=30, pady=10).pack(pady=30)
    
    def check_permissions(self):
        granted = sum(1 for var in self.permission_vars if var.get())
        if granted >= 3:
            self.show_login_screen()
        else:
            if messagebox.askyesno("Peringatan", "Beberapa izin tidak diberikan. Lanjutkan?"):
                self.show_login_screen()
    
    def show_login_screen(self):
        self.clear_window()
        self.root.geometry("400x500")
        
        # Notebook untuk tab
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Tab Login
        login_frame = ttk.Frame(notebook)
        notebook.add(login_frame, text="Login")
        
        ttk.Label(login_frame, text="Email / Telepon", font=('Helvetica', 10)).pack(pady=(40,5))
        self.login_username = ttk.Entry(login_frame, width=30)
        self.login_username.pack()
        
        ttk.Label(login_frame, text="Password", font=('Helvetica', 10)).pack(pady=(20,5))
        self.login_password = ttk.Entry(login_frame, width=30, show="•")
        self.login_password.pack()
        
        ttk.Button(login_frame, text="Login", command=self.do_login).pack(pady=30)
        
        ttk.Label(login_frame, text="Lupa password?", foreground="blue", cursor="hand2").pack()
        
        # Tab Register
        register_frame = ttk.Frame(notebook)
        notebook.add(register_frame, text="Daftar")
        
        fields = [
            ("Nama Lengkap", "reg_name"),
            ("Email", "reg_email"),
            ("Nomor Telepon", "reg_phone"),
            ("Password", "reg_password"),
            ("Konfirmasi Password", "reg_confirm")
        ]
        
        self.reg_entries = {}
        y_pos = 20
        for label, key in fields:
            ttk.Label(register_frame, text=label).place(x=50, y=y_pos)
            entry = ttk.Entry(register_frame, width=30, show="•" if "password" in key.lower() else "")
            entry.place(x=50, y=y_pos+25)
            self.reg_entries[key] = entry
            y_pos += 70
        
        ttk.Button(register_frame, text="Daftar", command=self.do_register).place(x=150, y=y_pos+10)
    
    def do_login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username dan password harus diisi!")
            return
        
        user = get_user_by_email(username) or get_user_by_phone(username)
        
        if user and user['password'] == password:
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
        
        if not all([name, email, phone, password, confirm]):
            messagebox.showerror("Error", "Semua field harus diisi!")
            return
        
        if '@' not in email:
            messagebox.showerror("Error", "Email tidak valid!")
            return
        
        if not phone.isdigit() or len(phone) < 10:
            messagebox.showerror("Error", "Nomor telepon tidak valid!")
            return
        
        if len(password) < 6:
            messagebox.showerror("Error", "Password minimal 6 karakter!")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Password tidak cocok!")
            return
        
        if get_user_by_email(email):
            messagebox.showerror("Error", "Email sudah terdaftar!")
            return
        
        if get_user_by_phone(phone):
            messagebox.showerror("Error", "Nomor telepon sudah terdaftar!")
            return
        
        user_id = create_user(name, email, phone, password)
        messagebox.showinfo("Sukses", "Registrasi berhasil! Silakan login.")
        
        # Pindah ke tab login
        self.show_login_screen()
    
    def show_dashboard(self):
        self.clear_window()
        self.root.geometry("1000x600")
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg='#667eea', width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        tk.Label(sidebar, text=f"Halo,\n{self.current_user_name}", 
                bg='#667eea', fg='white', font=('Helvetica', 12, 'bold'),
                justify='center').pack(pady=20)
        
        menu_items = [
            ("🏠 Dashboard", self.show_dashboard_home),
            ("📋 Data Diri", self.show_data_diri),
            ("📊 Monitoring", self.show_monitoring),
            ("🤒 Keluhan", self.show_keluhan),
            ("⏰ Pengingat Obat", self.show_pengingat),
            ("📜 Riwayat", self.show_riwayat),
            ("🤖 HealthMind", self.show_healthmind),
            ("👤 Akun", self.show_akun),
            ("🚪 Logout", self.logout)
        ]
        
        for text, command in menu_items:
            btn = tk.Button(sidebar, text=text, bg='#667eea', fg='white',
                           bd=0, font=('Helvetica', 10), command=command)
            btn.pack(fill="x", pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg='#5a67d8'))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg='#667eea'))
        
        # Main content
        self.main_content = tk.Frame(self.root, bg='white')
        self.main_content.pack(side="right", fill="both", expand=True)
        
        self.show_dashboard_home()
    
    def clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    def show_dashboard_home(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="DASHBOARD UTAMA", 
                font=('Helvetica', 18, 'bold'), bg='white').pack(pady=20)
        
        # Stats
        stats_frame = tk.Frame(self.main_content, bg='white')
        stats_frame.pack(pady=20)
        
        monitoring_count = len(get_monitoring(self.current_user_id, 100))
        keluhan_count = len(get_keluhan(self.current_user_id, 100))
        pengingat_count = len(get_pengingat(self.current_user_id))
        
        stats = [
            ("📊 Monitoring", monitoring_count),
            ("🤒 Keluhan", keluhan_count),
            ("⏰ Pengingat", pengingat_count)
        ]
        
        for i, (label, value) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='#f7fafc', relief='solid', bd=1, padx=20, pady=10)
            card.grid(row=0, column=i, padx=10)
            tk.Label(card, text=label, bg='#f7fafc', font=('Helvetica', 10)).pack()
            tk.Label(card, text=str(value), bg='#f7fafc', font=('Helvetica', 16, 'bold'),
                    fg='#667eea').pack()
        
        tk.Label(self.main_content, text=f"Selamat datang, {self.current_user_name}!",
                font=('Helvetica', 14), bg='white').pack(pady=40)
        
        tk.Label(self.main_content, text="Pilih menu di samping untuk memulai",
                font=('Helvetica', 11), bg='white', fg='gray').pack()
    
    def show_data_diri(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📋 DATA DIRI", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form frame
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
        
        tk.Button(form, text="💾 SIMPAN", bg='#48bb78', fg='white', padx=30, pady=5,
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
    
    def show_monitoring(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📊 MONITORING KESEHATAN", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form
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
        
        tk.Button(form, text="💾 SIMPAN", bg='#48bb78', fg='white', padx=30, pady=5,
                 command=self.save_monitoring).grid(row=row+2, column=0, pady=20)
        
        # Riwayat terakhir
        monitoring = get_monitoring(self.current_user_id, 5)
        if monitoring:
            tk.Label(self.main_content, text="Riwayat Monitoring:", 
                    font=('Helvetica', 12, 'bold'), bg='white').pack(pady=(20,10))
            
            list_frame = tk.Frame(self.main_content, bg='white')
            list_frame.pack()
            
            for m in monitoring:
                item = tk.Frame(list_frame, bg='#f7fafc', relief='solid', bd=1, padx=10, pady=5)
                item.pack(fill='x', pady=2, padx=20)
                text = f"{m['timestamp'][:16]} - {m['suhu']}°C, {m['berat']}kg, {m['tensi']}"
                tk.Label(item, text=text, bg='#f7fafc').pack()
    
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
    
    def show_keluhan(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="🤒 KELUHAN", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form sederhana
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        tk.Label(form, text="Keluhan:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.keluhan_text = tk.Text(form, width=50, height=3)
        self.keluhan_text.grid(row=1, column=0, pady=(0,10))
        
        tk.Label(form, text="Mulai kapan? (YYYY-MM-DD):", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.mulai_entry = tk.Entry(form, width=30)
        self.mulai_entry.grid(row=3, column=0, pady=(0,10))
        
        tk.Label(form, text="Tingkat nyeri (1-10):", bg='white').grid(row=4, column=0, sticky='w', pady=5)
        self.nyeri_entry = tk.Entry(form, width=30)
        self.nyeri_entry.grid(row=5, column=0, pady=(0,10))
        
        tk.Label(form, text="Lokasi nyeri:", bg='white').grid(row=6, column=0, sticky='w', pady=5)
        self.lokasi_entry = tk.Entry(form, width=30)
        self.lokasi_entry.grid(row=7, column=0, pady=(0,20))
        
        tk.Button(form, text="💾 SIMPAN", bg='#48bb78', fg='white', padx=30, pady=5,
                 command=self.save_keluhan_simple).grid(row=8, column=0, pady=20)
        
        # Riwayat keluhan
        keluhan = get_keluhan(self.current_user_id, 5)
        if keluhan:
            tk.Label(self.main_content, text="Riwayat Keluhan:", 
                    font=('Helvetica', 12, 'bold'), bg='white').pack(pady=(20,10))
            
            list_frame = tk.Frame(self.main_content, bg='white')
            list_frame.pack()
            
            for k in keluhan:
                item = tk.Frame(list_frame, bg='#f7fafc', relief='solid', bd=1, padx=10, pady=5)
                item.pack(fill='x', pady=2, padx=20)
                text = f"{k['timestamp'][:16]} - {k['keluhan'][:50]}..."
                tk.Label(item, text=text, bg='#f7fafc', wraplength=500, justify='left').pack()
    
    def save_keluhan_simple(self):
        keluhan = self.keluhan_text.get("1.0", tk.END).strip()
        mulai = self.mulai_entry.get().strip()
        
        try:
            nyeri = int(self.nyeri_entry.get())
            if nyeri < 1 or nyeri > 10:
                nyeri = 5
        except:
            nyeri = 5
        
        lokasi = self.lokasi_entry.get().strip()
        
        if not keluhan:
            messagebox.showerror("Error", "Keluhan harus diisi!")
            return
        
        data = {
            'keluhan': keluhan,
            'mulai': mulai,
            'frekuensi': '-',
            'nyeri': nyeri,
            'lokasi': lokasi,
            'gejala': [],
            'pernah': 'Tidak',
            'konsumsi_obat': 'Tidak',
            'nama_obat': ''
        }
        
        save_keluhan(self.current_user_id, data)
        messagebox.showinfo("Sukses", "Keluhan berhasil disimpan!")
        self.show_keluhan()
    
    def show_pengingat(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="⏰ PENGINGAT OBAT", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form
        form = tk.Frame(self.main_content, bg='white')
        form.pack(pady=20)
        
        tk.Label(form, text="Jumlah obat:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.jumlah_entry = tk.Entry(form, width=30)
        self.jumlah_entry.grid(row=1, column=0, pady=(0,10))
        
        tk.Label(form, text="Dosis (contoh: 500mg):", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.dosis_entry = tk.Entry(form, width=30)
        self.dosis_entry.grid(row=3, column=0, pady=(0,10))
        
        tk.Label(form, text="Frekuensi:", bg='white').grid(row=4, column=0, sticky='w', pady=5)
        self.frekuensi_combo = ttk.Combobox(form, values=['1x sehari', '2x sehari', '3x sehari'], width=27)
        self.frekuensi_combo.grid(row=5, column=0, pady=(0,20))
        
        tk.Button(form, text="💾 SIMPAN", bg='#48bb78', fg='white', padx=30, pady=5,
                 command=self.save_pengingat).grid(row=6, column=0, pady=20)
        
        # Daftar pengingat
        pengingat = get_pengingat(self.current_user_id)
        if pengingat:
            tk.Label(self.main_content, text="Daftar Pengingat:", 
                    font=('Helvetica', 12, 'bold'), bg='white').pack(pady=(20,10))
            
            list_frame = tk.Frame(self.main_content, bg='white')
            list_frame.pack()
            
            for p in pengingat:
                item = tk.Frame(list_frame, bg='#f7fafc', relief='solid', bd=1, padx=10, pady=5)
                item.pack(fill='x', pady=2, padx=20)
                text = f"{p['dosis']} - {p['frekuensi']} ({p['jumlah']} tablet)"
                tk.Label(item, text=text, bg='#f7fafc').pack()
    
    def save_pengingat(self):
        try:
            jumlah = int(self.jumlah_entry.get())
            dosis = self.dosis_entry.get().strip()
            frekuensi = self.frekuensi_combo.get()
            
            if not all([jumlah, dosis, frekuensi]):
                messagebox.showerror("Error", "Semua field harus diisi!")
                return
            
            data = {
                'jumlah': jumlah,
                'dosis': dosis,
                'bentuk': 'Tablet',
                'frekuensi': frekuensi,
                'aturan': 'Sesuai resep'
            }
            
            save_pengingat(self.current_user_id, data)
            messagebox.showinfo("Sukses", "Pengingat berhasil disimpan!")
            self.show_pengingat()
            
        except ValueError:
            messagebox.showerror("Error", "Jumlah obat harus angka!")
    
    def show_riwayat(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="📜 RIWAYAT KESEHATAN", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Button PDF
        tk.Button(self.main_content, text="📄 CETAK PDF", bg='#667eea', fg='white',
                 font=('Helvetica', 12), padx=30, pady=10,
                 command=self.export_pdf).pack(pady=20)
        
        # Tampilkan ringkasan
        info_frame = tk.Frame(self.main_content, bg='white', relief='solid', bd=1, padx=20, pady=20)
        info_frame.pack(pady=20, padx=50, fill='x')
        
        data_diri = get_data_diri(self.current_user_id)
        monitoring = len(get_monitoring(self.current_user_id, 100))
        keluhan = len(get_keluhan(self.current_user_id, 100))
        pengingat = len(get_pengingat(self.current_user_id))
        
        tk.Label(info_frame, text=f"📋 Data Diri: {'✓ Ada' if data_diri else '✗ Belum'}", 
                bg='white', font=('Helvetica', 11)).pack(anchor='w', pady=2)
        tk.Label(info_frame, text=f"📊 Monitoring: {monitoring} data", 
                bg='white', font=('Helvetica', 11)).pack(anchor='w', pady=2)
        tk.Label(info_frame, text=f"🤒 Keluhan: {keluhan} keluhan", 
                bg='white', font=('Helvetica', 11)).pack(anchor='w', pady=2)
        tk.Label(info_frame, text=f"⏰ Pengingat: {pengingat} aktif", 
                bg='white', font=('Helvetica', 11)).pack(anchor='w', pady=2)
    
    def export_pdf(self):
        try:
            # Cek apakah reportlab terinstall
            try:
                from reportlab.lib import colors
            except ImportError:
                messagebox.showerror("Error", 
                    "Library reportlab belum terinstall.\n\nInstall dengan: pip install reportlab")
                return
            
            # Pilih lokasi simpan
            filename = f"riwayat_{self.current_user_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                initialfile=filename,
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            
            if file_path:
                success = export_to_pdf(self.current_user_id, self.current_user_name, file_path)
                if success:
                    messagebox.showinfo("Sukses", f"PDF berhasil disimpan!\nLokasi: {file_path}")
                else:
                    messagebox.showerror("Error", "Gagal membuat PDF")
        
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
    
    def show_healthmind(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="🤖 HEALTHMIND ASSISTANT", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Chat area
        chat_frame = tk.Frame(self.main_content, bg='white')
        chat_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.chat_text = tk.Text(chat_frame, height=20, width=80, bg='#f7fafc')
        self.chat_text.pack(fill='both', expand=True)
        self.chat_text.insert('1.0', "🤖 HealthMind: Halo! Ada yang bisa saya bantu?\n")
        self.chat_text.config(state='disabled')
        
        # Input area
        input_frame = tk.Frame(self.main_content, bg='white')
        input_frame.pack(fill='x', padx=20, pady=10)
        
        self.chat_entry = tk.Entry(input_frame, width=70)
        self.chat_entry.pack(side='left', padx=(0,10))
        self.chat_entry.bind('<Return>', lambda e: self.send_chat())
        
        tk.Button(input_frame, text="Kirim", command=self.send_chat,
                 bg='#667eea', fg='white').pack(side='left')
    
    def send_chat(self):
        question = self.chat_entry.get().strip()
        if not question:
            return
        
        # Tampilkan pertanyaan
        self.chat_text.config(state='normal')
        self.chat_text.insert('end', f"\nAnda: {question}\n")
        
        # Dapatkan respons
        response = self.get_ai_response(question)
        self.chat_text.insert('end', f"🤖 HealthMind: {response}\n")
        self.chat_text.see('end')
        self.chat_text.config(state='disabled')
        
        self.chat_entry.delete(0, 'end')
    
    def get_ai_response(self, question):
        q = question.lower()
        
        if 'siapa pembuatmu' in q:
            return "Saya adalah asisten kesehatan dari aplikasi MAINTAIN HEALTH."
        
        if 'makanan' in q and 'diabetes' in q:
            return "Makanan untuk diabetes: sayuran hijau, ikan, kacang-kacangan, oatmeal."
        
        if 'demam' in q:
            return "Cara turunkan demam: kompres air hangat, minum air putih, istirahat."
        
        if 'batuk' in q:
            return "Untuk batuk: minum air hangat + madu, istirahat cukup."
        
        return "Terima kasih atas pertanyaannya. Jaga kesehatan selalu!"
    
    def show_akun(self):
        self.clear_main_content()
        
        tk.Label(self.main_content, text="👤 AKUN SAYA", 
                font=('Helvetica', 16, 'bold'), bg='white').pack(pady=10)
        
        # Ambil data user
        with closing(sqlite3.connect(DB_FILE)) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE id = ?", (self.current_user_id,))
            user = c.fetchone()
        
        if user:
            info_frame = tk.Frame(self.main_content, bg='#f7fafc', relief='solid', bd=1, padx=20, pady=20)
            info_frame.pack(pady=20, padx=50, fill='x')
            
            tk.Label(info_frame, text=f"Nama: {user['name']}", 
                    bg='#f7fafc', font=('Helvetica', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Email: {user['email']}", 
                    bg='#f7fafc', font=('Helvetica', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Telepon: {user['phone']}", 
                    bg='#f7fafc', font=('Helvetica', 11)).pack(anchor='w', pady=2)
            tk.Label(info_frame, text=f"Terdaftar: {user['created_at'][:16]}", 
                    bg='#f7fafc', font=('Helvetica', 11)).pack(anchor='w', pady=2)
        
        # Button logout
        tk.Button(self.main_content, text="🚪 LOGOUT", bg='#f56565', fg='white',
                 font=('Helvetica', 12), padx=30, pady=10,
                 command=self.logout).pack(pady=30)
    
    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.current_user_id = None
            self.current_user_name = None
            self.show_login_screen()

# ==================== MAIN PROGRAM ====================

def main():
    root = tk.Tk()
    app = MaintainHealthApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()