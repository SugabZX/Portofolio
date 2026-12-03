# Portofolio Dinamis — Bagus Anderias Liunokas

Website **Portofolio / CV Dinamis** berbasis **Flask (Python)** dengan backend
SQLite. Terdiri dari **halaman publik** untuk menampilkan profil dan **dasbor
admin** untuk mengelola seluruh isi portofolio (CRUD).

Dibuat untuk memenuhi tugas **UTS Pemrograman Web**.

---

## 1. Deskripsi Proyek

Aplikasi ini memiliki dua sisi:

| Sisi | Alamat | Keterangan |
|------|--------|-----------|
| **Publik** | `/` | Menampilkan profil, about, portofolio, layanan, skill, pengalaman, dan kontak. Seluruh isi diambil dari database. |
| **Admin** | `/admin` | Halaman pengelola untuk menambah, mengubah, dan menghapus data. Dilindungi login. |

Data tersimpan di **SQLite** (`instance/portfolio.db`) sehingga tidak memerlukan
database server terpisah.

---

## 2. Teknologi

- **Backend:** Python 3.10+ , Flask, Werkzeug (hashing password)
- **Database:** SQLite (via modul `sqlite3` bawaan Python)
- **Frontend:** HTML5, CSS3 (responsif), JavaScript vanilla, Jinja2
- **Font:** Manrope, Sora, JetBrains Mono (Google Fonts)
- **Server produksi:** Gunicorn

---

## 3. Struktur Folder

```
portofolio/
├── app.py                 # Aplikasi Flask: route publik + admin + validasi
├── models.py              # Skema & seed database SQLite
├── requirements.txt       # Dependensi Python
├── README.md              # File ini
├── .env.example           # Contoh variabel lingkungan
├── .gitignore
├── instance/
│   └── portfolio.db       # Database (dibuat otomatis saat pertama jalan)
├── static/
│   ├── css/
│   │   └── styles.css     # Seluruh stylesheet
│   ├── js/
│   │   └── script.js      # Interaksi (menu, accordion, lightbox)
│   └── images/
│       ├── profile.jpg    # Foto profil
│       ├── about.jpg      # Foto about
│       ├── hero_bg.png
│       └── project_images/    # Gambar proyek (project1–4.jpg)
│           ├── project1.jpg
│           ├── project2.jpg
│           ├── project3.jpg
│           └── project4.jpg
└── templates/
    ├── index.html         # Halaman publik (dinamis, Jinja2)
    ├── login.html         # Halaman login admin
    ├── admin.html         # Dasbor: daftar data + aksi CRUD
    ├── admin_form.html    # Form tambah/edit data
    └── admin_profile.html # Form edit profil
```

---

## 4. Cara Menjalankan Lokal

### Langkah 1 — Siapkan virtual environment

```bash
cd portofolio
python -m venv .venv
```

Aktifkan:

- **Linux / macOS**
  ```bash
  source .venv/bin/activate
  ```
- **Windows (PowerShell)**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```

### Langkah 2 — Install dependensi

```bash
pip install -r requirements.txt
```

### Langkah 3 — (Opsional) Salin file environment

```bash
cp .env.example .env
```

Ubah `SECRET_KEY`, `ADMIN_USERNAME`, dan `ADMIN_PASSWORD` sesuai keinginan.
Jika `.env` tidak dibuat, aplikasi memakai nilai bawaan
(`admin` / `admin123`) — **ganti sebelum deploy**.

### Langkah 4 — Jalankan

```bash
python app.py
```

Buka browser:

- Situs publik: **http://localhost:5000/**
- Dasbor admin: **http://localhost:5000/admin**

Database `instance/portfolio.db` dibuat otomatis saat pertama kali dijalankan,
 lengkap dengan data awal (profil, skill, proyek, pengalaman, dll).

## 5. Fitur CRUD

Seluruh data dikelola dari `/admin` dengan validasi di server:

| Data | Tabel | Contoh field |
|------|-------|--------------|
| Profil | `profile` | nama, headline, bio, email, telepon, lokasi, foto |
| Kartu About | `about_cards` | ikon, judul, deskripsi |
| Statistik | `stats` | nilai, label |
| Skill | `skills` | nama, persentase (0–100), level, lama |
| Proyek | `projects` | judul, deskripsi, gambar, tag, tahun, label, badge |
| Layanan | `services` | ikon, judul, deskripsi |
| Pengalaman | `experiences` | tipe (work/education/course), judul, org, tahun |

**Validasi** antara lain: field wajib diisi, persentase harus angka 0–100,
tipe pengalaman hanya `work`/`education`/`course`, dan email harus mengandung `@`.

Operasi yang tersedia: **Create** (Tambah), **Read** (tampil di situs & dasbor),
**Update** (Edit), **Delete** (Hapus).

---

## 6. Deploy ke Render

1. Buat **repository GitHub** (publik) lalu unggah seluruh folder proyek.
2. Masuk ke [render.com](https://render.com) → **New → Web Service**.
3. Hubungkan repository, lalu isi:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Instance Type:** Free
4. Tambahkan **Environment Variables**:
   - `SECRET_KEY` = string acak yang panjang
   - `ADMIN_USERNAME` / `ADMIN_PASSWORD`
   - `PYTHON_VERSION` = `3.12.4` (opsional)
5. Render memberikan URL publik, misalnya:
   `https://nama-anda.onrender.com`

### Alternatif: render.yaml

File `render.yaml` (opsional) mempercepat konfigurasi Blueprint.

### Catatan penting: SQLite di Render

File system pada service Render bersifat sementara: isi file hilang saat
deploy/restart (dan service free turun setelah 15 menit tidak aktif). Karena
aplikasi memakai SQLite, data yang sudah diubah di dasbor (proyek, skill, pesan
kontak) akan kembali ke data awal saat instance restart atau redeploy. Aplikasi
otomatis membuat dan mengisi ulang database saat pertama kali diakses, jadi situs
tetap tampil normal.

Bila kamu butuh data yang benar-benar tetap, ada dua opsi:

1. **Render Disk** (instance berbayar): tambah disk di path `/var/data`, lalu
   set environment variable `DATABASE_URL=/var/data/portfolio.db`.
2. **Pindah ke PostgreSQL** (mis. Neon atau Supabase) dengan mengubah
   `models.py` ke driver `psycopg`.

Selain itu, service free akan "tidur" setelah 15 menit tidak ada akses, jadi
kunjungan pertama setelah itu butuh waktu beberapa detik untuk hidup lagi.

---

## 7. Catatan Keamanan

- Ganti `SECRET_KEY` dan kredensial admin sebelum deploy.
- Jangan meng-commit folder `.venv/`, `instance/`, atau `.env`
  (sudah ada di `.gitignore`).
- Hak akses dasbor `/admin` dilindungi sesi login.

---

© 2026 Bagus Anderias Liunokas
