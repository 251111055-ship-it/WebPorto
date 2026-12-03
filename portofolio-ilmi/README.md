# Portofolio Dinamis - Ilmi Handoyo Nugroho

Website portofolio/CV dinamis untuk UTS Pemrograman Web. Halaman publik menampilkan profil,
proyek, skill, pendidikan, dan pengalaman. Dasbor pengelola (`/admin`) dipakai untuk
mengubah semua isi tersebut (CRUD penuh dengan validasi input).

Teknologi: Python Flask + SQLite (backend), HTML/CSS/JS dengan GSAP, ScrollTrigger, dan Lenis (frontend).

## Menjalankan secara lokal
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000. Dasbor: http://127.0.0.1:5000/login
(default `admin` / `admin123`). Ubah lewat environment variable `ADMIN_USER`,
`ADMIN_PASS`, dan `SECRET_KEY`.

## Deploy
Start command: `gunicorn app:app` (contoh: Render, Railway, atau PythonAnywhere).
Isi environment variable di atas pada layanan hosting.

## Foto profil
Foto bawaan ada di `static/foto.jpg`. Foto bisa diganti lewat dasbor (`/admin`, bagian Foto profil). Foto hasil unggah disimpan di `static/uploads/` dan tidak ikut Git, jadi unggah ulang setelah deploy atau ganti `static/foto.jpg`.
