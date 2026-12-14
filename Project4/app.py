from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

import mysql.connector

from werkzeug.security import generate_password_hash, check_password_hash

from functools import wraps

app = Flask(__name__)

"""
----------------------
MYSQL CONFIGURATION
----------------------
"""
app.secret_key = "dev_secret_key"
db_config = {
    "host" : "127.0.0.1",
    "user" : "flaskuser",
    "password" : "password123",
    "database" : "flask_auth"
}

# -------------------------
# Database Config for Todo 
# -------------------------
app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'flaskuser'
app.config['MYSQL_PASSWORD'] = 'password123'
app.config['MYSQL_DB'] = 'todo_db'

# Database Connection
db = mysql.connector.connect(
    host=app.config['MYSQL_HOST'],
    user=app.config['MYSQL_USER'],
    password=app.config['MYSQL_PASSWORD'],
    database=app.config['MYSQL_DB']
)

# connect to the database
def get_db_connection():
    return mysql.connector.connect(**db_config)

"""
----------------------
LOADING PAGE
----------------------
"""
@app.route('/')
def home():
    return redirect(url_for('login'))


"""
----------------------
LOGIN ROUTE
----------------------
"""
@app.route('/login', methods = ['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Fetch user by email only
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            # Verify the hashed password
            if user and check_password_hash(user['password'], password):
                session['username'] = user['username']
                return redirect(url_for("dashboard"))
            
            else:
                flash("Invalid email or password")  
                     
        finally:
            cursor.close()
            conn.close()

    return render_template("login.html")


"""
----------------------
DASHBOARD ROUTE
----------------------
"""
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username = session['username'])
    return redirect(url_for('login'))


"""
----------------------
LOGOUT ROUTE
----------------------
"""
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

"""
----------------------
SIGNUP ROUTE
----------------------
"""
@app.route('/signup', methods = ['GET', 'POST'])
def signup():
    if request.method == "POST":
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # hash the password
        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users(username, email, password) VALUES(%s, %s, %s)", (username, email, hashed_password))
            conn.commit()
            flash("Account created successfully!")
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash("Error creating account.")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

    return render_template("signup.html")


# -------------------------
# ToDo Route
# -------------------------
@app.route("/")
def index():
    return render_template("todo.html")

# -------------------------
# Get All Tasks
# -------------------------
@app.route("/get_tasks", methods=["GET"])
def get_tasks():
    try:
        with db.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM tasks")
            tasks = cursor.fetchall()
        return jsonify(tasks)
    except mysql.connector.Error as e:
        return jsonify({"ERROR...": str(e)}), 500

# -------------------------
# Add New Task
# -------------------------
@app.route("/add_task", methods=["POST"])
def add_task():
    data = request.get_json()
    task = data.get("task")
    
    if task:
        cursor = db.cursor()
        cursor.execute("INSERT INTO tasks (task) VALUES (%s)", (task,))
        db.commit()
        cursor.close()
        return jsonify({"status": "success"})
    
    return jsonify({"status": "error"})

# -------------------------
# Delete Task
# -------------------------
@app.route("/delete_task", methods=["POST"])
def delete_task():
    data = request.get_json()
    task_id = data.get("id")
    cursor = db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    db.commit()
    cursor.close()
    return jsonify({"status": "deleted"})



"""
----------------------
RUN APP
----------------------
"""
if __name__ == "__main__":
    app.run(debug=True)




