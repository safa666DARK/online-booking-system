from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, session
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = "secret_key_for_session"  # یک مقدار تصادفی امن‌تر بعداً بگذار

@app.route("/")
def index():
    return render_template("index.html")

def get_db_connection():
    conn = sqlite3.connect("booking_system.db")
    conn.row_factory = sqlite3.Row
    return conn

import hashlib

@app.route("/register_admin", methods=["GET", "POST"])
def register_admin():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM admins WHERE username=?", (username,))
        existing = cur.fetchone()
        if existing:
            conn.close()
            return "این نام کاربری قبلاً ثبت شده!"

        cur.execute("INSERT INTO admins (username, password) VALUES (?, ?)", (username, hashed_password))
        conn.commit()
        conn.close()
        return redirect("/login")

    return render_template("register_admin.html")

# صفحهٔ فرم رزرو
@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        date = request.form["date"]
        time = request.form["time"]

        conn = get_db_connection()
        cur = conn.cursor()

        # ذخیرهٔ کاربر
        cur.execute("INSERT INTO users (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
        user_id = cur.lastrowid

        # ذخیرهٔ رزرو
        cur.execute(
            "INSERT INTO bookings (user_id, date, time, status) VALUES (?, ?, ?, ?)",
            (user_id, date, time, "pending")
        )

        conn.commit()
        conn.close()
        return redirect("/success")

    return render_template("reserve.html")

# صفحهٔ موفقیت
@app.route("/success")
def success():
    return "رزرو شما با موفقیت ثبت شد!"

# ورود مدیر
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # تبدیل رمز وارد شده به hash
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, hashed_password))
        admin = cur.fetchone()
        conn.close()

        if check_password_hash(admin["password"], password):
        # ورود موفق
            session["admin"] = admin["username"]
            return redirect("/admin/bookings")
        else:
            return "نام کاربری یا رمز عبور اشتباه است!"

    return render_template("login.html")

# خروج مدیر
@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect("/login")

# پنل مدیریت رزروها (تنها تعریف این مسیر)
@app.route("/admin/bookings")
def admin_bookings():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT bookings.id, users.name, users.phone, users.email, bookings.date, bookings.time, bookings.status
        FROM bookings
        JOIN users ON bookings.user_id = users.id
    """)
    bookings = cur.fetchall()
    conn.close()

    return render_template("admin_bookings.html", bookings=bookings)

# تغییر وضعیت رزرو
@app.route("/admin/update/<int:booking_id>/<status>")
def update_booking(booking_id, status):
    if not session.get("admin_logged_in"):
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE bookings SET status=? WHERE id=?", (status, booking_id))
    conn.commit()
    conn.close()
    return redirect("/admin/bookings")

if __name__ == "__main__":
    app.run(debug=True)
