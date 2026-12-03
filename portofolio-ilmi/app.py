import os, re, sqlite3, uuid
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, g, abort)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ganti-ini-saat-deploy")
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "portfolio.db")
os.makedirs(os.path.join(BASE, "static", "uploads"), exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "admin123")
KINDS = {"skill": "Skill", "project": "Proyek",
         "experience": "Pengalaman", "education": "Pendidikan"}


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()


def init_db():
    c = sqlite3.connect(DB)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS profile(id INTEGER PRIMARY KEY, name TEXT, nim TEXT,
      kelas TEXT, campus TEXT, role TEXT, bio TEXT, email TEXT, github TEXT, foto TEXT);
    CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY AUTOINCREMENT,
      kind TEXT NOT NULL, title TEXT NOT NULL, subtitle TEXT, period TEXT,
      description TEXT, link TEXT);
    """)
    if not c.execute("SELECT 1 FROM profile").fetchone():
        c.execute("INSERT INTO profile VALUES(1,?,?,?,?,?,?,?,?,?)", (
            "Ilmi Handoyo Nugroho", "251111055", "B",
            "Universitas Nahdlatul Ulama Yogyakarta", "Mahasiswa Informatika",
            "Saya Ilmi, mahasiswa Informatika UNU Yogyakarta angkatan 2025. Semester ini "
            "saya belajar basis data, jaringan komputer, statistika, UI/UX, dan "
            "pemrograman web. Situs ini adalah UTS Pemrograman Web saya.",
            "", "", ""))
        seed = [
            ("skill", "Python dan Flask", "", "", "", ""),
            ("skill", "HTML, CSS, JavaScript", "", "", "", ""),
            ("skill", "SQL Oracle", "", "", "", ""),
            ("skill", "Desain UI/UX", "", "", "", ""),
            ("project", "Logical design kotak P3K", "Basis Data, kelompok", "2026",
             "Makalah, PPT, dan skrip SQL Oracle untuk mengelola isi kotak P3K dan obat "
             "rumah tangga, termasuk tanggal kedaluwarsanya.", ""),
            ("project", "Ideation dan wireframe UI/UX", "UI/UX Design, kelompok", "2026",
             "Merumuskan ide, user flow, dan low fidelity wireframe dari hasil user research.", ""),
            ("project", "Evaluasi layanan e-learning", "Statistika Informatika", "2026",
             "Studi kasus dua server e-learning, dihitung dengan Bayes, binomial, Poisson, "
             "dan distribusi normal.", ""),
            ("project", "Portofolio dinamis", "Pemrograman Web", "2026",
             "Situs yang sedang Anda buka: Flask, SQLite, dasbor CRUD, animasi GSAP.", ""),
            ("education", "S1 Informatika", "UNU Yogyakarta, kelas B", "2025 sampai sekarang",
             "", ""),
        ]
        c.executemany("INSERT INTO entries(kind,title,subtitle,period,description,link)"
                      " VALUES(?,?,?,?,?,?)", seed)
    c.commit()
    c.close()


def login_required(f):
    @wraps(f)
    def wrap(*a, **k):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return f(*a, **k)
    return wrap


def validate(form):
    d = {k: form.get(k, "").strip() for k in
         ("title", "subtitle", "period", "description", "link")}
    err = []
    if not 2 <= len(d["title"]) <= 100:
        err.append("Judul harus 2-100 karakter.")
    if len(d["subtitle"]) > 100 or len(d["period"]) > 40:
        err.append("Subjudul maksimal 100 karakter dan periode 40 karakter.")
    if len(d["description"]) > 500:
        err.append("Deskripsi maksimal 500 karakter.")
    if d["link"] and not re.match(r"^https?://\S+$", d["link"]):
        err.append("Link harus diawali http:// atau https://")
    return d, err


@app.route("/")
def index():
    p = db().execute("SELECT * FROM profile WHERE id=1").fetchone()
    rows = db().execute("SELECT * FROM entries ORDER BY id DESC").fetchall()
    by = {k: [r for r in rows if r["kind"] == k] for k in KINDS}
    return render_template("index.html", p=p, by=by)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if (request.form.get("username") == ADMIN_USER
                and request.form.get("password") == ADMIN_PASS):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Username atau password salah.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin")
@login_required
def admin():
    p = db().execute("SELECT * FROM profile WHERE id=1").fetchone()
    rows = db().execute("SELECT * FROM entries ORDER BY kind, id DESC").fetchall()
    return render_template("admin.html", p=p, rows=rows, kinds=KINDS)


@app.route("/admin/profile", methods=["POST"])
@login_required
def save_profile():
    f = {k: request.form.get(k, "").strip() for k in
         ("name", "nim", "kelas", "campus", "role", "bio", "email", "github")}
    if len(f["name"]) < 2 or len(f["bio"]) > 600:
        flash("Nama minimal 2 karakter dan bio maksimal 600 karakter.")
    elif f["github"] and not f["github"].startswith("http"):
        flash("Link GitHub harus diawali http:// atau https://")
    else:
        db().execute("UPDATE profile SET name=:name,nim=:nim,kelas=:kelas,campus=:campus,"
                     "role=:role,bio=:bio,email=:email,github=:github WHERE id=1", f)
        db().commit()
        flash("Profil disimpan.")
    return redirect(url_for("admin"))


@app.errorhandler(413)
def too_big(_):
    flash("Ukuran file maksimal 3 MB.")
    return redirect(url_for("admin"))


@app.route("/admin/foto", methods=["POST"])
@login_required
def upload_foto():
    f = request.files.get("foto")
    ext = os.path.splitext(f.filename or "")[1].lower() if f else ""
    if ext not in (".jpg", ".jpeg", ".png", ".webp"):
        flash("Pilih foto berformat JPG, PNG, atau WEBP (maksimal 3 MB).")
        return redirect(url_for("admin"))
    name = "uploads/" + uuid.uuid4().hex + ext
    f.save(os.path.join(BASE, "static", name))
    old = db().execute("SELECT foto FROM profile WHERE id=1").fetchone()["foto"]
    if old and old.startswith("uploads/"):
        try:
            os.remove(os.path.join(BASE, "static", old))
        except OSError:
            pass
    db().execute("UPDATE profile SET foto=? WHERE id=1", (name,))
    db().commit()
    flash("Foto profil diperbarui.")
    return redirect(url_for("admin"))


@app.route("/admin/add/<kind>", methods=["GET", "POST"])
@login_required
def add(kind):
    if kind not in KINDS:
        abort(404)
    d = {}
    if request.method == "POST":
        d, err = validate(request.form)
        if not err:
            db().execute("INSERT INTO entries(kind,title,subtitle,period,description,link)"
                         " VALUES(?,?,?,?,?,?)", (kind, d["title"], d["subtitle"],
                         d["period"], d["description"], d["link"]))
            db().commit()
            flash("Data ditambahkan.")
            return redirect(url_for("admin"))
        for e in err:
            flash(e)
    return render_template("form.html", label=KINDS[kind], e=d)


@app.route("/admin/edit/<int:eid>", methods=["GET", "POST"])
@login_required
def edit(eid):
    row = db().execute("SELECT * FROM entries WHERE id=?", (eid,)).fetchone()
    if not row:
        abort(404)
    d = dict(row)
    if request.method == "POST":
        d, err = validate(request.form)
        if not err:
            db().execute("UPDATE entries SET title=?,subtitle=?,period=?,description=?,"
                         "link=? WHERE id=?", (d["title"], d["subtitle"], d["period"],
                         d["description"], d["link"], eid))
            db().commit()
            flash("Data diperbarui.")
            return redirect(url_for("admin"))
        for e in err:
            flash(e)
    return render_template("form.html", label=KINDS[row["kind"]], e=d)


@app.route("/admin/delete/<int:eid>", methods=["POST"])
@login_required
def delete(eid):
    db().execute("DELETE FROM entries WHERE id=?", (eid,))
    db().commit()
    flash("Data dihapus.")
    return redirect(url_for("admin"))


init_db()
if __name__ == "__main__":
    app.run(debug=True)
