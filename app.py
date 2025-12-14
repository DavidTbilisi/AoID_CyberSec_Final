# app.py
from flask import Flask, request, session, redirect, url_for, render_template_string, abort
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "CHANGE_ME_IN_PROD"  # not the student's task

DB_PATH = "app.db"

# ------------------------
# HTML TEMPLATES (fixed)
# ------------------------

LOGIN_TEMPLATE = """
<!doctype html>
<title>Login</title>
<h1>Login</h1>
<form method="post">
  <label>Username: <input name="username"></label><br>
  <label>Password: <input name="password" type="password"></label><br>
  <button type="submit">Login</button>
</form>
<p style="color:red;">{{ error }}</p>
"""

DASHBOARD_TEMPLATE = """
<!doctype html>
<title>Dashboard</title>
<h1>Welcome, {{ user['username'] }}!</h1>
<p>Your role: {{ user['role'] }}</p>
<p><a href="{{ url_for('admin_panel') }}">Admin panel</a> (will 403 if not admin)</p>
<p><a href="{{ url_for('logout') }}">Logout</a></p>
"""

ADMIN_TEMPLATE = """
<!doctype html>
<title>Admin</title>
<h1>Admin panel</h1>
<p>Only for admins.</p>
<p><a href="{{ url_for('dashboard') }}">Back</a></p>
"""

# ------------------------
# DB HELPERS (fixed)
# ------------------------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Run once to create a basic users table with an example user.
    You, as the teacher, can prepare DB in advance; student does NOT touch this.
    """
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT UNIQUE NOT NULL,
          password_hash TEXT NOT NULL,
          role TEXT NOT NULL,
          last_login_ip TEXT,
          last_login_at TEXT
        )
    """)
    conn.commit()
    conn.close()

# ------------------------
# SECURITY HELPERS (student work)
# ------------------------

# SECURITY-TODO 1:
# Implement secure password hashing + verification (e.g. bcrypt/argon2).
# Right now, these are intentionally WRONG (plain-text pass-through).
def hash_password(plain_password: str) -> str:
    """Return a secure hash of the password."""
    # SECURITY-TODO: replace with bcrypt/argon2, add salt, etc.
    return plain_password  # INSECURE PLACEHOLDER

def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Verify password using the same algorithm as hash_password."""
    # SECURITY-TODO: replace with proper verification call
    return plain_password == stored_hash  # INSECURE PLACEHOLDER


# SECURITY-TODO 2:
# Implement RBAC decorator that checks the logged-in user's role.
def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def login_required(view_func):
    def wrapper(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper

def role_required(required_role):
    def decorator(view_func):
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                return redirect(url_for("login"))
            # SECURITY-TODO: enforce role check properly
            # RIGHT NOW: role is NOT actually checked.
            # Student must implement something like:
            # if user["role"] != required_role: abort(403)
            return view_func(*args, **kwargs)
        wrapper.__name__ = view_func.__name__
        return wrapper
    return decorator


# SECURITY-TODO 3:
# Security logging of suspicious events (failed logins, geo-anomalies, etc.)
def log_security_event(event_type: str, username: str | None, details: str):
    """Append security events to a log file."""
    # This function is implemented; student must CALL it at the right places.
    ts = datetime.utcnow().isoformat()
    line = f"{ts} | {event_type} | {username or '-'} | {details}\n"
    with open("security.log", "a", encoding="utf-8") as f:
        f.write(line)


# ------------------------
# AUTH ROUTES (student fixes security)
# ------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # SECURITY-TODO 4: input validation
        # e.g. length limits, allowed chars, etc.
        # For now there is NO validation.

        conn = get_db()
        cur = conn.cursor()

        # SECURITY-TODO 5: SQL injection protection
        # This is INTENTIONALLY vulnerable example:
        # DO NOT leave it like this in final solution.
        #
        # Student must REWRITE using parameterized query.
        insecure_query = f"""
            SELECT * FROM users WHERE username = '{username}'
        """
        cur.execute(insecure_query)  # VULNERABLE
        row = cur.fetchone()
        conn.close()

        # SECURITY-TODO 6: proper password verification
        if row and verify_password(password, row["password_hash"]):
            # login ok
            session["user_id"] = row["id"]

            # SECURITY-TODO 7: geo / IP anomaly detection
            # Compare previous IP/region vs current one and log suspicious events.
            current_ip = request.remote_addr or "unknown"
            # - read row["last_login_ip"]
            # - if impossible travel / big change, call log_security_event(...)
            # - update last_login_ip / last_login_at in DB

            return redirect(url_for("dashboard"))
        else:
            # failed login
            # SECURITY-TODO 8: log failed attempts (BRUTE FORCE/ACCOUNT ABUSE)
            log_security_event("failed_login", username, "Wrong username or password")
            error = "Invalid credentials"

    return render_template_string(LOGIN_TEMPLATE, error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    return render_template_string(DASHBOARD_TEMPLATE, user=user)


@app.route("/admin")
@login_required
@role_required("admin")
def admin_panel():
    # Only admins should reach here if role_required is implemented correctly
    return render_template_string(ADMIN_TEMPLATE)


# ------------------------
# ONE-TIME DB PREP HOOK
# ------------------------

@app.cli.command("init-db")
def init_db_command():
    """Flask CLI: `flask init-db`."""
    init_db()
    print("DB initialized. Now insert users manually with hashed passwords.")


if __name__ == "__main__":
    # For local testing only
    app.run(debug=True)
