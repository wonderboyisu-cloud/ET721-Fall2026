import os

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

from flask_sqlalchemy import SQLAlchemy

import mysql.connector

from werkzeug.security import generate_password_hash, check_password_hash

from werkzeug.utils import secure_filename

from functools import wraps

app = Flask(__name__)

"""
----------------------
Login, Signup and Dashboard Page
----------------------
"""

# ----------------------
# MYSQL CONFIGURATION
# ----------------------
app.secret_key = "dev_secret_key"
auth_db_config = {
    "host" : "127.0.0.1",
    "user" : "flaskuser",
    "password" : "password123",
    "database" : "flask_auth"
}

# connect to the database
def auth_get_db_connection():
    return mysql.connector.connect(**auth_db_config)


# ----------------------
# LOADING PAGE
# ----------------------
@app.route('/')
def home():
    return redirect(url_for('login'))


# ----------------------
# LOGIN ROUTE
# ----------------------
@app.route('/login', methods = ['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = auth_get_db_connection()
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


# ----------------------
# DASHBOARD ROUTE
# ----------------------
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username = session['username'])
    return redirect(url_for('login'))


# ----------------------
# LOGOUT ROUTE
# ----------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ----------------------
# SIGNUP ROUTE
# ----------------------
@app.route('/signup', methods = ['GET', 'POST'])
def signup():
    if request.method == "POST":
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # hash the password
        hashed_password = generate_password_hash(password)

        conn = auth_get_db_connection()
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


"""
----------------------
Todo Page
----------------------
"""

# -------------------------
# Database Config for Todo 
# -------------------------
app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'flaskuser'
app.config['MYSQL_PASSWORD'] = 'password123'
app.config['MYSQL_DB'] = 'todo_db'

# Database Connection
todo_db = mysql.connector.connect(
    host=app.config['MYSQL_HOST'],
    user=app.config['MYSQL_USER'],
    password=app.config['MYSQL_PASSWORD'],
    database=app.config['MYSQL_DB']
)

@app.route("/todo")
def todo():
    return render_template("todo.html")

# -------------------------
# Get All Tasks
# -------------------------
@app.route("/get_tasks", methods=["GET"])
def get_tasks():
    try:
        with todo_db.cursor(dictionary=True) as cursor:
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
        cursor = todo_db.cursor()
        cursor.execute("INSERT INTO tasks (task) VALUES (%s)", (task,))
        todo_db.commit()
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
    cursor = todo_db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    todo_db.commit()
    cursor.close()
    return jsonify({"status": "deleted"})


"""
----------------------
Blog Page
----------------------
"""

# database connection
def blog_get_db_connection():
    return mysql.connector.connect(
        host = "127.0.0.1",
        user = 'flaskuser',
        password = 'password123',
        database = "blogDB"
    )


@app.route('/blogindex')
def blogindex():
    return render_template('blogindex.html')

# Display blogs
@app.route('/blogs')
def blogs():
    connection = blog_get_db_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT blog.id, users.username, blog.title, blog.content, blog.created_at FROM blog JOIN users ON blog.user_id = users.userid")

    # get all the data and store them in 'data'
    data = cursor.fetchall()
    
    return render_template('blogs.html', blogs = data)

@app.route('/add_blog', methods =['GET', 'POST'])
def add_blog():
    username = request.form['username']
    email = request.form['email']
    title = request.form['title']
    content = request.form['content']

    connection = blog_get_db_connection()
    try:
        cursor = connection.cursor()
        try:
            # insert into table users
            cursor.execute("INSERT INTO users(username, email) VALUES(%s, %s)", (username,email))
            
            connection.commit()

            # store the id of the last row that was inserted into the database
            user_id = cursor.lastrowid

            # insert data into table blog
            cursor.execute("INSERT INTO blog(user_id, title, content) VALUES(%s, %s, %s)", (user_id, title, content))
            connection.commit()
        finally:
            cursor.close()
    finally:
        connection.close()


    return redirect(url_for('blogs'))


"""
----------------------
Image Upload Page
----------------------
"""

# -------------------------
# file configuration
# -------------------------
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16*1024*1024

ALLOWED_EXTENTIONS = {'png', 'jpg', 'jpeg', 'gif'}

# -------------------------
# MYSQL Connection
# -------------------------
img_db_config = {
    'host':'localhost',
    'user':'flaskuser',
    'password' : 'password123',
    'database' : 'images_app'
}

def img_get_db_connection():
    return mysql.connector.connect(**img_db_config)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENTIONS


# -------------------
# LOADING PAGE
# -------------------
@app.route('/img')
def img():
    conn = img_get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM images ORDER BY uploaded_at DESC')
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('img.html', images=images)

# -------------------
# Upload image route 
# -------------------
@app.route('/upload', methods = ['POST'])
def upload():
    if 'image' not in request.files:
        return jsonify({'error':'No file found'}), 400

    file = request.files['image']

    if file.filename == "":
        return jsonify({'error':'No selected file'}), 400

    if file and allowed_file(file.filename):
        original = secure_filename(file.filename)
        name, ext = os.path.splitext(original)

        # If the name is taken, try photo_1.jpg, photo_2.jpg, ...
        filename = original
        counter = 1
        while os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], filename)):
            filename = f"{name}_{counter}{ext}"
            counter += 1

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        conn = img_get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO images(filename) VALUES(%s)", (filename, ))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message" : "Image uploaded successfully"})

    return jsonify({"error" : "Invalid file type"}), 400

# -------------------
# DELETE IMAGE ROUTE 
# -------------------
@app.route('/delete/<int:id>', methods = ['DELETE'])
def delete_image(id):
    conn = img_get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT filename FROM images where id = %s', (id,))
    image = cursor.fetchone()

    # FIX: avoid crash if the image id doesn't exist
    if image is None:
        cursor.close()
        conn.close()
        return jsonify({'error': 'Image not found'}), 404

    # delete from database
    cursor.execute ('DELETE FROM images where id = %s', (id,))
    conn.commit()
    cursor.close()
    conn.close()

    # delete the file from filesystem 
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)

    return jsonify({'message' : "Image deleted successfully "})


"""
----------------------
RUN APP
----------------------
"""
if __name__ == "__main__":
    app.run(debug=True)




