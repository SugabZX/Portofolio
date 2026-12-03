"""Aplikasi Portofolio Dinamis — Flask + SQLite.

Jalankan lokal:
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python app.py
"""
import os
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from models import DB_PATH, get_db, init_db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "ganti-di-production")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# ---------------------------------------------------------------------------
# Konfigurasi form & validasi per jenis data
# ---------------------------------------------------------------------------
# (field, tipe input, label)
FIELD_CONFIG = {
    "about_cards": [
        ("icon", "text", "Ikon (emoji)"),
        ("title", "text", "Judul"),
        ("description", "textarea", "Deskripsi"),
    ],
    "stats": [
        ("value", "text", "Nilai"),
        ("label", "text", "Label"),
    ],
    "skills": [
        ("name", "text", "Nama Skill"),
        ("percent", "number", "Persentase (0-100)"),
        ("level", "text", "Level"),
        ("years", "text", "Lama Pengalaman"),
    ],
    "projects": [
        ("title", "text", "Judul Proyek"),
        ("description", "textarea", "Deskripsi"),
        ("image", "text", "Path Gambar"),
        ("tag", "text", "Tag"),
        ("year", "text", "Tahun"),
        ("label", "text", "Label"),
        ("badge", "text", "Badge"),
    ],
    "services": [
        ("icon", "text", "Ikon (emoji)"),
        ("title", "text", "Judul Layanan"),
        ("description", "textarea", "Deskripsi"),
    ],
    "experiences": [
        ("type", "select", "Tipe"),
        ("title", "text", "Judul"),
        ("org", "text", "Organisasi / Instansi"),
        ("year", "text", "Tahun"),
        ("description", "textarea", "Deskripsi"),
    ],
}

REQUIRED_FIELDS = {
    "about_cards": ["title"],
    "stats": ["value", "label"],
    "skills": ["name"],
    "projects": ["title"],
    "services": ["title"],
    "experiences": ["title", "type"],
}

EXP_TYPES = ["work", "education", "course"]


def validate(kind, form):
    """Validasi input form. Mengembalikan (data_bersih, daftar_error)."""
    errors = []
    data = {}

    for field, ftype, _label in FIELD_CONFIG[kind]:
        value = form.get(field, "").strip()
        data[field] = value

        if field in REQUIRED_FIELDS.get(kind, []) and not value:
            errors.append(f"{field} wajib diisi.")

        if kind == "skills" and field == "percent":
            if value == "":
                errors.append("Persentase wajib diisi.")
            else:
                try:
                    num = int(value)
                    if num < 0 or num > 100:
                        errors.append("Persentase harus antara 0 dan 100.")
                    else:
                        data[field] = num
                except ValueError:
                    errors.append("Persentase harus berupa angka.")
                    data[field] = 0

        if kind == "experiences" and field == "type" and value not in EXP_TYPES:
            errors.append("Tipe pengalaman tidak valid.")
            data[field] = "work"

    return data, errors


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


def ensure_admin_user():
    conn = get_db()
    try:
        row = conn.execute("SELECT id FROM users WHERE username = ?", (ADMIN_USERNAME,)).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (ADMIN_USERNAME, generate_password_hash(ADMIN_PASSWORD)),
            )
            conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Helper query
# ---------------------------------------------------------------------------
def fetch_profile(conn):
    return conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()


def fetch_all(conn, table):
    return conn.execute(f"SELECT * FROM {table} ORDER BY sort_order, id").fetchall()


# ---------------------------------------------------------------------------
# Halaman publik
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    conn = get_db()
    try:
        data = {
            "profile": fetch_profile(conn),
            "about_cards": fetch_all(conn, "about_cards"),
            "stats": fetch_all(conn, "stats"),
            "skills": fetch_all(conn, "skills"),
            "projects": fetch_all(conn, "projects"),
            "services": fetch_all(conn, "services"),
            "experiences": fetch_all(conn, "experiences"),
        }
    finally:
        conn.close()
    return render_template("index.html", **data)


@app.route("/about")
def about_redirect():
    return redirect(url_for("index") + "#about")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        errors = []
        if not name:
            errors.append("Nama wajib diisi.")
        if not email or "@" not in email:
            errors.append("Email tidak valid.")
        if not message:
            errors.append("Pesan wajib diisi.")

        if errors:
            for e in errors:
                flash(e, "error")
        else:
            conn = get_db()
            try:
                conn.execute(
                    """INSERT INTO messages (name, email, message, created_at)
                       VALUES (?,?,?, datetime('now'))""",
                    (name, email, message),
                )
                conn.commit()
            finally:
                conn.close()
            flash("Pesan terkirim. Terima kasih!", "success")
        return redirect(url_for("index") + "#contact")

    return redirect(url_for("index") + "#contact")


# ---------------------------------------------------------------------------
# Autentikasi admin
# ---------------------------------------------------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        try:
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
        finally:
            conn.close()

        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
        if user and check_password_hash(user["password_hash"], password):
            session["admin"] = True
            if is_ajax:
                return jsonify(ok=True, redirect=url_for("admin"))
            return redirect(request.args.get("next") or url_for("admin"))
        if is_ajax:
            return jsonify(ok=False, error="Username atau password salah."), 401
        flash("Username atau password salah.", "error")

    return render_template("login.html")


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Dasbor admin
# ---------------------------------------------------------------------------
@app.route("/admin")
@login_required
def admin():
    conn = get_db()
    try:
        data = {
            "profile": fetch_profile(conn),
            "tables": {
                t: fetch_all(conn, t)
                for t in ["about_cards", "stats", "skills", "projects", "services", "experiences"]
            },
        }
    finally:
        conn.close()
    return render_template("admin.html", **data)


@app.route("/admin/profile", methods=["GET", "POST"])
@login_required
def admin_profile():
    conn = get_db()
    try:
        if request.method == "POST":
            fields = ["name", "headline", "role", "bio", "email", "phone",
                      "location", "photo", "about_title", "about_bio"]
            errors = []
            values = []
            for f in fields:
                v = request.form.get(f, "").strip()
                values.append(v)
                if f in ("name", "headline", "about_title", "about_bio") and not v:
                    errors.append(f"{f} wajib diisi.")
            if "@" not in values[4]:
                errors.append("Email tidak valid.")

            if errors:
                for e in errors:
                    flash(e, "error")
            else:
                conn.execute(
                    """UPDATE profile SET name=?, headline=?, role=?, bio=?, email=?,
                       phone=?, location=?, photo=?, about_title=?, about_bio=?
                       WHERE id = 1""",
                    tuple(values),
                )
                conn.commit()
                flash("Profil berhasil diperbarui.", "success")
            return redirect(url_for("admin"))

        profile = fetch_profile(conn)
    finally:
        conn.close()
    return render_template("admin_profile.html", profile=profile)


@app.route("/admin/<kind>/create", methods=["GET", "POST"])
@login_required
def admin_create(kind):
    if kind not in FIELD_CONFIG:
        abort(404)

    conn = get_db()
    try:
        if request.method == "POST":
            data, errors = validate(kind, request.form)
            if errors:
                for e in errors:
                    flash(e, "error")
            else:
                cols = [f for f, _t, _l in FIELD_CONFIG[kind]]
                placeholders = ",".join(["?"] * len(cols))
                conn.execute(
                    f"INSERT INTO {kind} ({','.join(cols)}, sort_order) "
                    f"VALUES ({placeholders}, 99)",
                    [data[c] for c in cols],
                )
                conn.commit()
                flash("Data berhasil ditambahkan.", "success")
                return redirect(url_for("admin"))
        # GET → tampilkan form
        fields = FIELD_CONFIG[kind]
    finally:
        conn.close()
    return render_template("admin_form.html", kind=kind, fields=fields, item=None)


@app.route("/admin/<kind>/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def admin_edit(kind, item_id):
    if kind not in FIELD_CONFIG:
        abort(404)

    conn = get_db()
    try:
        item = conn.execute(
            f"SELECT * FROM {kind} WHERE id = ?", (item_id,)
        ).fetchone()
        if item is None:
            abort(404)

        if request.method == "POST":
            data, errors = validate(kind, request.form)
            if errors:
                for e in errors:
                    flash(e, "error")
            else:
                cols = [f for f, _t, _l in FIELD_CONFIG[kind]]
                conn.execute(
                    f"UPDATE {kind} SET " + ", ".join(f"{c}=?" for c in cols) + " WHERE id=?",
                    [data[c] for c in cols] + [item_id],
                )
                conn.commit()
                flash("Data berhasil diperbarui.", "success")
                return redirect(url_for("admin"))
        fields = FIELD_CONFIG[kind]
    finally:
        conn.close()
    return render_template("admin_form.html", kind=kind, fields=fields, item=item)


@app.route("/admin/<kind>/<int:item_id>/delete", methods=["POST"])
@login_required
def admin_delete(kind, item_id):
    if kind not in FIELD_CONFIG:
        abort(404)
    conn = get_db()
    try:
        conn.execute(f"DELETE FROM {kind} WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()
    flash("Data berhasil dihapus.", "success")
    return redirect(url_for("admin"))


@app.cli.command("init-db")
def init_db_command():
    init_db()
    print("Database dibuat:", DB_PATH)


@app.before_request
def _ensure_db():
    if not os.path.exists(DB_PATH):
        init_db()
        ensure_admin_user()


if __name__ == "__main__":
    init_db()
    ensure_admin_user()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
