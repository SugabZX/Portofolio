"""Model database SQLite untuk Portofolio Dinamis.

Skema didefinisikan dengan SQL murni (sqlite3) agar ringan tanpa ORM.
"""
import os
import sqlite3
from datetime import datetime

DB_PATH = os.environ.get(
    "DATABASE_URL",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance", "portfolio.db"),
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    name TEXT NOT NULL,
    headline TEXT NOT NULL,
    role TEXT,
    bio TEXT,
    email TEXT,
    phone TEXT,
    location TEXT,
    photo TEXT,
    about_title TEXT,
    about_bio TEXT,
    stats_note TEXT
);

CREATE TABLE IF NOT EXISTS about_cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    icon TEXT,
    title TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    value TEXT NOT NULL,
    label TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    percent INTEGER NOT NULL DEFAULT 0,
    level TEXT,
    years TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    image TEXT,
    tag TEXT,
    year TEXT,
    label TEXT,
    badge TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    icon TEXT,
    title TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS experiences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL DEFAULT 'work',
    title TEXT NOT NULL,
    org TEXT,
    year TEXT,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def get_db():
    """Buka koneksi SQLite baru."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Buat tabel dan isi data awal bila masih kosong."""
    conn = get_db()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        seed(conn)
    finally:
        conn.close()


def seed(conn):
    """Isi data awal hanya jika tabel masih kosong."""
    cur = conn.execute("SELECT COUNT(*) AS n FROM profile")
    if cur.fetchone()["n"] == 0:
        conn.execute(
            """INSERT INTO profile
               (id, name, headline, role, bio, email, phone, location, photo,
                about_title, about_bio)
               VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "Bagus Anderias Liunokas",
                "Web Developer & Cyber Security",
                "Mahasiswa Informatika · Magelang, Indonesia",
                "Mahasiswa Informatika yang tertarik pada pengembangan web, keamanan siber, "
                "dan bug bounty. Mengerjakan proyek portofolio, bootcamp web pentesting, "
                "serta terus belajar teknologi terbaru.",
                "bagusgun8@gmail.com",
                "+6285726514975",
                "Magelang, Indonesia",
                "images/profile.jpg",
                "Belajar sendiri untuk menguasai suatu keterampilan dengan minat atau ketertarikan yang besar pada Cyber Security",
                "Halo, nama saya Bagus Anderias Liunokas, mahasiswa Informatika di "
                "Universitas Nahdlatul Ulama Yogyakarta. Saya tertarik pada pengembangan "
                "web dan keamanan siber. Saya gemar menyelesaikan CTF, mengikuti bootcamp "
                "web pentesting, serta terus belajar teknologi terbaru. Tujuan saya adalah "
                "menjadi seorang pentester yang kompeten sambil mendukung lingkungan yang "
                "lebih aman.",
            ),
        )

    if conn.execute("SELECT COUNT(*) AS n FROM about_cards").fetchone()["n"] == 0:
        conn.executemany(
            "INSERT INTO about_cards (icon, title, description, sort_order) VALUES (?,?,?,?)",
            [
                ("🌐", "Web Development", "HTML, CSS, JavaScript, Python", 1),
                ("🔐", "Web Pentesting", "Pengujian kerentanan aplikasi web & jaringan", 2),
                ("🕵️", "Bug Bounty", "Pelacakan kerentanan (pemula)", 3),
                ("📦", "Automation", "Skrip Python untuk otomatisasi", 4),
            ],
        )

    if conn.execute("SELECT COUNT(*) AS n FROM stats").fetchone()["n"] == 0:
        conn.executemany(
            "INSERT INTO stats (value, label, sort_order) VALUES (?,?,?)",
            [("4+", "Skills", 1), ("3", "Projects", 2),
             ("2025", "Experience", 3), ("Open", "Freelance", 4)],
        )

    if conn.execute("SELECT COUNT(*) AS n FROM skills").fetchone()["n"] == 0:
        conn.executemany(
            "INSERT INTO skills (name, percent, level, years, sort_order) VALUES (?,?,?,?,?)",
            [
                ("Web Development", 70, "Professional", "5 years", 1),
                ("Linux (Debian)", 70, "Intermediate", "8 years", 2),
                ("Web Pentesting", 40, "Intermediate", "3 years", 3),
                ("Bug Bounty", 30, "Beginner", "1 years", 4),
                ("Python", 30, "Beginner", "1 years", 5),
            ],
        )

    if conn.execute("SELECT COUNT(*) AS n FROM projects").fetchone()["n"] == 0:
        conn.executemany(
            """INSERT INTO projects
               (title, description, image, tag, year, label, badge, sort_order)
               VALUES (?,?,?,?,?,?,?,?)""",
            [
                ("Portofolio Cabinet",
                 "Website portofolio interaktif bertema arcade cabinet.",
                 "images/project_images/project1.jpg", "Web App", "2026",
                 "Interactive", "HTML · CSS · JS", 1),
                ("Web Pentesting Lab",
                 "Latihan otomatis recon, SQLi dan XSS menggunakan Python.",
                 "images/project_images/project2.jpg", "Security", "2026",
                 "Security Lab", "Python", 2),
                ("Python Analyzer",
                 "Skrip sederhana untuk menganalisis log dan membaca file teks.",
                 "images/project_images/project3.jpg", "Scripting", "2026",
                 "Automation", "Python", 3),
                ("Bug Bounty Reports",
                 "Laporan temuan kerentanan hasil CTF & eksplorasi (pemula).",
                 "images/project_images/project4.jpg", "Security", "2026",
                 "CTF", "Bug Bounty", 4),
            ],
        )

    if conn.execute("SELECT COUNT(*) AS n FROM services").fetchone()["n"] == 0:
        conn.executemany(
            "INSERT INTO services (icon, title, description, sort_order) VALUES (?,?,?,?)",
            [
                ("🌐", "Web Development",
                 "Pembuatan situs dan aplikasi web responsif, cepat, dan aman.", 1),
                ("🔍", "Web Pentesting",
                 "Pengujian kerentanan aplikasi web menggunakan OWASP Top 10.", 2),
                ("🕵️", "Bug Bounty",
                 "Pelacakan kerentanan dan penemuan bug dengan pendekatan legal.", 3),
                ("🛡️", "Security Solutions",
                 "Perlindungan jaringan, server, dan mitigasi ancaman siber.", 4),
            ],
        )

    if conn.execute("SELECT COUNT(*) AS n FROM experiences").fetchone()["n"] == 0:
        conn.executemany(
            """INSERT INTO experiences (type, title, org, year, description, sort_order)
               VALUES (?,?,?,?,?,?)""",
            [
                ("course", "Bootcamp Web Pentesting", "Codelamp", "2025",
                 "Mengerjakan bootcamp Web Pentesting selama 1 bulan. Mempelajari dasar "
                 "keamanan web, pengujian kerentanan, dan metodologi pentest "
                 "(OWASP Top 10, recon, eksploitasi dasar).", 1),
                ("education", "Mahasiswa Informatika", "Universitas Nahdlatul Ulama",
                 "2025 — Sekarang",
                 "Mahasiswa Informatika, Kelas B, Universitas Nahdlatul Ulama Yogyakarta "
                 "(NIM 251111065). Fokus pada pengembangan web dan keamanan siber.", 2),
                ("work", "Freelance Web Developer", "Self-employed", "2025 — Sekarang",
                 "Terbuka untuk kerja sama freelance. Mengerjakan proyek web dan analisis "
                 "keamanan sambil mempelajari teknologi terbaru.", 3),
            ],
        )

    conn.commit()


if __name__ == "__main__":
    init_db()
    print("Database siap di:", DB_PATH)
