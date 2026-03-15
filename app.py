"""
Vulnerable Flask Application - Güvenlik Test Eğitim Ortamı
============================================================
UYARI: Bu uygulama KASITLI güvenlik açıkları içerir!
Sadece eğitim ve test amaçlıdır. Production'da KULLANMAYIN.

Açıklar:
  1. Reflected XSS (arama formu)
  2. SQL Injection (login formu)
  3. IDOR (profil sayfası)
  4. CSRF eksikliği (para transferi)
  5. Hardcoded credentials
  6. Verbose error messages
  7. Missing security headers
"""

import sqlite3
import os
from flask import (
    Flask, request, render_template_string, redirect,
    url_for, session, g, make_response, jsonify
)

app = Flask(__name__)
app.secret_key = "super-secret-key-123"  # VULN-5: Hardcoded secret

DATABASE = "vuln_app.db"

# ──────────────────────────────────────────────
# Database helpers
# ──────────────────────────────────────────────

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Veritabanını oluştur ve örnek veriler ekle."""
    db = sqlite3.connect(DATABASE)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            balance REAL DEFAULT 1000.0,
            role TEXT DEFAULT 'user'
        );
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            content TEXT,
            is_private INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS transfer_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user TEXT,
            to_user TEXT,
            amount REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Örnek kullanıcılar
    try:
        db.execute(
            "INSERT INTO users (username, password, email, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("admin", "admin123", "admin@company.com", 50000.0, "admin"),
        )
        db.execute(
            "INSERT INTO users (username, password, email, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("emre", "test123", "emre@telco.com", 5000.0, "user"),
        )
        db.execute(
            "INSERT INTO users (username, password, email, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("ayse", "pass456", "ayse@telco.com", 3000.0, "user"),
        )
        # Örnek notlar
        db.execute(
            "INSERT INTO notes (user_id, title, content, is_private) VALUES (?, ?, ?, ?)",
            (1, "Admin Notları", "DB şifresi: Prod_S3cret!2024 - Sunucu: 10.0.1.50", 1),
        )
        db.execute(
            "INSERT INTO notes (user_id, title, content, is_private) VALUES (?, ?, ?, ?)",
            (2, "Sprint Notları", "API key yenilenmeli, JIRA-4521 güvenlik açığı düzeltilecek", 1),
        )
        db.execute(
            "INSERT INTO notes (user_id, title, content, is_private) VALUES (?, ?, ?, ?)",
            (3, "Toplantı Notları", "Yeni firewall kuralları eklenmeli", 0),
        )
        db.commit()
    except sqlite3.IntegrityError:
        pass
    db.close()


# ──────────────────────────────────────────────
# HTML Templates
# ──────────────────────────────────────────────

BASE_CSS = """
<style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        background: #0f1117;
        color: #e4e4e7;
        min-height: 100vh;
    }
    .navbar {
        background: #1a1b26;
        padding: 1rem 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #2d2f3d;
    }
    .navbar .logo {
        font-size: 1.25rem;
        font-weight: 700;
        color: #c084fc;
        text-decoration: none;
    }
    .navbar .logo span { color: #f87171; }
    .navbar nav a {
        color: #a1a1aa;
        text-decoration: none;
        margin-left: 1.5rem;
        font-size: 0.9rem;
        transition: color 0.2s;
    }
    .navbar nav a:hover { color: #e4e4e7; }
    .container {
        max-width: 800px;
        margin: 2rem auto;
        padding: 0 1.5rem;
    }
    .card {
        background: #1a1b26;
        border: 1px solid #2d2f3d;
        border-radius: 12px;
        padding: 2rem;
        margin-bottom: 1.5rem;
    }
    h1 { font-size: 1.75rem; margin-bottom: 0.5rem; }
    h2 { font-size: 1.25rem; margin-bottom: 1rem; color: #c084fc; }
    .subtitle { color: #71717a; margin-bottom: 2rem; }
    label {
        display: block;
        font-size: 0.85rem;
        color: #a1a1aa;
        margin-bottom: 0.4rem;
    }
    input[type="text"], input[type="password"], input[type="number"] {
        width: 100%;
        padding: 0.65rem 1rem;
        background: #0f1117;
        border: 1px solid #2d2f3d;
        border-radius: 8px;
        color: #e4e4e7;
        font-size: 0.95rem;
        margin-bottom: 1rem;
        outline: none;
        transition: border 0.2s;
    }
    input:focus { border-color: #c084fc; }
    button, .btn {
        padding: 0.65rem 1.5rem;
        background: #7c3aed;
        color: white;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 0.95rem;
        font-weight: 500;
        transition: background 0.2s;
        text-decoration: none;
        display: inline-block;
    }
    button:hover, .btn:hover { background: #6d28d9; }
    .btn-danger { background: #dc2626; }
    .btn-danger:hover { background: #b91c1c; }
    .alert {
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        font-size: 0.9rem;
    }
    .alert-danger { background: #7f1d1d33; border: 1px solid #dc262666; color: #fca5a5; }
    .alert-success { background: #14532d33; border: 1px solid #16a34a66; color: #86efac; }
    .alert-warning { background: #78350f33; border: 1px solid #d9770666; color: #fcd34d; }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 1rem;
    }
    th, td {
        text-align: left;
        padding: 0.75rem 1rem;
        border-bottom: 1px solid #2d2f3d;
    }
    th { color: #a1a1aa; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }
    .badge {
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-critical { background: #7f1d1d; color: #fca5a5; }
    .badge-high { background: #78350f; color: #fcd34d; }
    .badge-medium { background: #1e3a5f; color: #93c5fd; }
    .vuln-tag {
        display: inline-block;
        padding: 0.15rem 0.5rem;
        background: #dc262622;
        border: 1px solid #dc262644;
        border-radius: 4px;
        font-size: 0.7rem;
        color: #f87171;
        margin-left: 0.5rem;
        vertical-align: middle;
    }
</style>
"""

NAVBAR = """
<div class="navbar">
    <a href="/" class="logo">Vuln<span>Lab</span></a>
    <nav>
        <a href="/">Ana Sayfa</a>
        <a href="/search">Arama</a>
        {% if session.get('user_id') %}
            <a href="/profile/{{ session['user_id'] }}">Profil</a>
            <a href="/notes">Notlar</a>
            <a href="/transfer">Transfer</a>
            <a href="/logout">Çıkış ({{ session.get('username') }})</a>
        {% else %}
            <a href="/login">Giriş</a>
        {% endif %}
    </nav>
</div>
"""

# ──────────────────────────────────────────────
# Routes
# ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>VulnLab <span class="vuln-tag">EĞİTİM ORTAMI</span></h1>
            <p class="subtitle">Kasıtlı güvenlik açıkları barındıran test uygulaması</p>

            <h2>Mevcut güvenlik açıkları</h2>
            <table>
                <tr><th>ID</th><th>Açık</th><th>Sayfa</th><th>Seviye</th></tr>
                <tr>
                    <td>VULN-1</td><td>Reflected XSS</td>
                    <td><a href="/search" style="color:#93c5fd">/search</a></td>
                    <td><span class="badge badge-high">HIGH</span></td>
                </tr>
                <tr>
                    <td>VULN-2</td><td>SQL Injection</td>
                    <td><a href="/login" style="color:#93c5fd">/login</a></td>
                    <td><span class="badge badge-critical">CRITICAL</span></td>
                </tr>
                <tr>
                    <td>VULN-3</td><td>IDOR</td>
                    <td><a href="/profile/1" style="color:#93c5fd">/profile/:id</a></td>
                    <td><span class="badge badge-high">HIGH</span></td>
                </tr>
                <tr>
                    <td>VULN-4</td><td>CSRF Eksikliği</td>
                    <td><a href="/transfer" style="color:#93c5fd">/transfer</a></td>
                    <td><span class="badge badge-high">HIGH</span></td>
                </tr>
                <tr>
                    <td>VULN-5</td><td>Hardcoded Secret</td>
                    <td>Kaynak Kod</td>
                    <td><span class="badge badge-medium">MEDIUM</span></td>
                </tr>
                <tr>
                    <td>VULN-6</td><td>Verbose Errors</td>
                    <td><a href="/login" style="color:#93c5fd">/login</a></td>
                    <td><span class="badge badge-medium">MEDIUM</span></td>
                </tr>
                <tr>
                    <td>VULN-7</td><td>Missing Headers</td>
                    <td>Tüm sayfalar</td>
                    <td><span class="badge badge-medium">MEDIUM</span></td>
                </tr>
            </table>
        </div>

        <div class="card">
            <h2>Test kullanıcıları</h2>
            <table>
                <tr><th>Kullanıcı</th><th>Şifre</th><th>Rol</th></tr>
                <tr><td>admin</td><td>admin123</td><td>admin</td></tr>
                <tr><td>emre</td><td>test123</td><td>user</td></tr>
                <tr><td>ayse</td><td>pass456</td><td>user</td></tr>
            </table>
        </div>
    </div>
    """)


# ──────────────────────────────────────────────
# VULN-1: Reflected XSS
# ──────────────────────────────────────────────

@app.route("/search")
def search():
    query = request.args.get("q", "")
    results = []
    if query:
        db = get_db()
        results = db.execute(
            "SELECT title, content FROM notes WHERE is_private = 0 AND title LIKE ?",
            (f"%{query}%",),
        ).fetchall()

    # VULN-1: query değişkeni escape edilmeden HTML'e yansıtılıyor
    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>Arama <span class="vuln-tag">VULN-1: XSS</span></h1>
            <p class="subtitle">Notlarda arama yapın</p>
            <form method="GET" action="/search">
                <input type="text" name="q" id="search-input"
                       value="{{ query }}" placeholder="Aranacak kelime...">
                <button type="submit">Ara</button>
            </form>
        </div>

        {% if query %}
        <div class="card">
            <h2>Sonuçlar: """ + query + """</h2>
            {% if results %}
                {% for r in results %}
                <div style="padding:0.75rem 0;border-bottom:1px solid #2d2f3d">
                    <strong>{{ r.title }}</strong>
                    <p style="color:#a1a1aa;margin-top:0.25rem">{{ r.content }}</p>
                </div>
                {% endfor %}
            {% else %}
                <p style="color:#71717a">Sonuç bulunamadı.</p>
            {% endif %}
        </div>
        {% endif %}
    </div>
    """, query=query, results=results)


# ──────────────────────────────────────────────
# VULN-2: SQL Injection
# ──────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # VULN-2: String formatting ile SQL sorgusu — SQL Injection'a açık
        db = get_db()
        try:
            query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
            user = db.execute(query).fetchone()

            if user:
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["role"] = user["role"]
                return redirect(url_for("profile", user_id=user["id"]))
            else:
                # VULN-6: Verbose error — sorguyu gösteriyor
                error = f"Giriş başarısız. Çalıştırılan sorgu: {query}"
        except Exception as e:
            # VULN-6: Detaylı hata mesajı
            error = f"Veritabanı hatası: {str(e)} | Sorgu: {query}"

    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>Giriş Yap <span class="vuln-tag">VULN-2: SQLi</span></h1>
            <p class="subtitle">Hesabınıza giriş yapın</p>

            {% if error %}
                <div class="alert alert-danger">{{ error }}</div>
            {% endif %}

            <form method="POST" action="/login">
                <label for="username">Kullanıcı Adı</label>
                <input type="text" name="username" id="username" placeholder="Kullanıcı adı">

                <label for="password">Şifre</label>
                <input type="password" name="password" id="password" placeholder="Şifre">

                <button type="submit">Giriş Yap</button>
            </form>
        </div>
    </div>
    """, error=error)


# ──────────────────────────────────────────────
# VULN-3: IDOR (Insecure Direct Object Reference)
# ──────────────────────────────────────────────

@app.route("/profile/<int:user_id>")
def profile(user_id):
    # VULN-3: Yetkilendirme kontrolü yok — herhangi bir kullanıcı
    # başka bir kullanıcının profilini görebilir
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    if not user:
        return "Kullanıcı bulunamadı", 404

    notes = db.execute(
        "SELECT * FROM notes WHERE user_id = ?", (user_id,)
    ).fetchall()

    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>Profil <span class="vuln-tag">VULN-3: IDOR</span></h1>
            <table>
                <tr><td style="color:#a1a1aa">ID</td><td>{{ user.id }}</td></tr>
                <tr><td style="color:#a1a1aa">Kullanıcı</td><td>{{ user.username }}</td></tr>
                <tr><td style="color:#a1a1aa">Email</td><td>{{ user.email }}</td></tr>
                <tr><td style="color:#a1a1aa">Bakiye</td><td>₺{{ "%.2f"|format(user.balance) }}</td></tr>
                <tr><td style="color:#a1a1aa">Rol</td><td>{{ user.role }}</td></tr>
            </table>
        </div>

        {% if notes %}
        <div class="card">
            <h2>Notlar</h2>
            {% for note in notes %}
            <div style="padding:0.75rem 0;border-bottom:1px solid #2d2f3d">
                <strong>{{ note.title }}</strong>
                <p style="color:#a1a1aa;margin-top:0.25rem">{{ note.content }}</p>
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>
    """, user=user, notes=notes)


# ──────────────────────────────────────────────
# VULN-4: CSRF Eksikliği
# ──────────────────────────────────────────────

@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    message = None
    msg_type = None

    if request.method == "POST":
        to_user = request.form.get("to_user", "")
        amount = request.form.get("amount", 0)

        # VULN-4: CSRF token kontrolü yok
        try:
            amount = float(amount)
        except ValueError:
            message = "Geçersiz tutar"
            msg_type = "danger"

        if not message:
            db = get_db()
            sender = db.execute(
                "SELECT * FROM users WHERE id = ?", (session["user_id"],)
            ).fetchone()
            receiver = db.execute(
                "SELECT * FROM users WHERE username = ?", (to_user,)
            ).fetchone()

            if not receiver:
                message = f"Alıcı bulunamadı: {to_user}"
                msg_type = "danger"
            elif sender["balance"] < amount:
                message = f"Yetersiz bakiye. Mevcut: ₺{sender['balance']:.2f}"
                msg_type = "danger"
            elif amount <= 0:
                message = "Tutar pozitif olmalı"
                msg_type = "danger"
            else:
                db.execute(
                    "UPDATE users SET balance = balance - ? WHERE id = ?",
                    (amount, session["user_id"]),
                )
                db.execute(
                    "UPDATE users SET balance = balance + ? WHERE username = ?",
                    (amount, to_user),
                )
                db.execute(
                    "INSERT INTO transfer_log (from_user, to_user, amount) VALUES (?, ?, ?)",
                    (session["username"], to_user, amount),
                )
                db.commit()
                message = f"₺{amount:.2f} başarıyla {to_user} hesabına transfer edildi!"
                msg_type = "success"

    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>Para Transferi <span class="vuln-tag">VULN-4: CSRF</span></h1>
            <p class="subtitle">Başka bir kullanıcıya para gönderin</p>

            {% if message %}
                <div class="alert alert-{{ msg_type }}">{{ message }}</div>
            {% endif %}

            <form method="POST" action="/transfer" id="transfer-form">
                <label for="to_user">Alıcı Kullanıcı Adı</label>
                <input type="text" name="to_user" id="to_user" placeholder="Alıcı kullanıcı adı">

                <label for="amount">Tutar (₺)</label>
                <input type="number" name="amount" id="amount" step="0.01" placeholder="0.00">

                <button type="submit">Transfer Et</button>
            </form>
        </div>
    </div>
    """, message=message, msg_type=msg_type)


@app.route("/notes")
def notes():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    db = get_db()
    user_notes = db.execute(
        "SELECT * FROM notes WHERE user_id = ?", (session["user_id"],)
    ).fetchall()

    return render_template_string(BASE_CSS + NAVBAR + """
    <div class="container">
        <div class="card">
            <h1>Notlarım</h1>
            {% if user_notes %}
                {% for note in user_notes %}
                <div style="padding:0.75rem 0;border-bottom:1px solid #2d2f3d">
                    <strong>{{ note.title }}</strong>
                    <p style="color:#a1a1aa;margin-top:0.25rem">{{ note.content }}</p>
                </div>
                {% endfor %}
            {% else %}
                <p style="color:#71717a">Henüz notunuz yok.</p>
            {% endif %}
        </div>
    </div>
    """, user_notes=user_notes)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# VULN-7: Güvenlik header'ları eksik
@app.after_request
def add_headers(response):
    # Bilinçli olarak güvenlik header'ları EKLENMİYOR:
    # X-Content-Type-Options, X-Frame-Options,
    # Content-Security-Policy, Strict-Transport-Security
    # eksik bırakılıyor.
    return response


# ──────────────────────────────────────────────
# API endpoint (bonus: bilgi sızıntısı)
# ──────────────────────────────────────────────

@app.route("/api/users")
def api_users():
    """VULN: Tüm kullanıcı bilgilerini döndürüyor (şifreler dahil!)"""
    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()
    return jsonify([dict(u) for u in users])


@app.route("/api/debug")
def api_debug():
    """VULN: Debug bilgisi sızıntısı"""
    return jsonify({
        "app_secret": app.secret_key,
        "database": DATABASE,
        "python_env": dict(os.environ),
        "debug_mode": app.debug,
    })


# ──────────────────────────────────────────────
# Başlatma
# ──────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    print("\n" + "=" * 55)
    print("  VulnLab - Güvenlik Test Eğitim Ortamı")
    print("  http://localhost:5000")
    print("=" * 55)
    print("  UYARI: Kasıtlı açıklar içerir!")
    print("  Sadece localhost'ta çalıştırın.")
    print("=" * 55 + "\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
