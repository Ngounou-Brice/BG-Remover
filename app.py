from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
# from mysql.connector.cursor import MySQLCursorDict
# from mysql.connector import connect, Error

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # Change this to something secure

# ------------------ Database Helper ------------------
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",        # Your MySQL username
        password="",        # Your MySQL password
        database="Data_bd" # Database name (created in init_db)
    )

# ------------------ Initialize Database ------------------
def init_db():
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password=""
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS Data_bd")
    cursor.close()
    conn.close()

    # Connect to the new database and create table if not exists
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL
        )
    ''')
    conn.commit()
    cursor.close()
    conn.close()

init_db()

# ------------------ Routes ------------------

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('remover'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        row = cursor.fetchone()
        conn.close()

        if row:
            user = {"id": row[0], "email": row[1], "password": row[2]}
        else:
            user = None

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['email'] = user['email']
            return redirect(url_for('remover'))
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, hashed_password))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for('login'))
        except pymysql.connect.IntegrityError:
            flash("Email already exists.", "error")
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/remover')
def remover():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('remover.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ------------------ Main ------------------
if __name__ == '__main__':
    app.run(debug=True)
