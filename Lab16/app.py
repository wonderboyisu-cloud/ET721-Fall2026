import os
from flask import Flask, render_template, request, jsonify
import  mysql.connector
from werkzeug.utils import secure_filename

app = Flask(__name__)

"""
-------------------
file configuration
-------------------
"""
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16*1024*1024

ALLOWED_EXTENTIONS = {'png', 'jpg', 'jpeg', 'gif'}

"""
-------------------
MYSQL Connection
-------------------
"""
db_config = {
    'host':'localhost',
    'user':'flaskuser',
    'password' : 'password123',
    'database' : 'images_app'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENTIONS

"""
-------------------
LOADING PAGE
-------------------
"""
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM images ORDER BY uploaded_at DESC')
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', images=images)

"""
-------------------
Upload image route 
-------------------
"""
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

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO images(filename) VALUES(%s)", (filename, ))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message" : "Image uploaded successfully"})

    return jsonify({"error" : "Invalid file type"}), 400

"""
-------------------
DELETE IMAGE ROUTE 
-------------------
"""
@app.route('/delete/<int:id>', methods = ['DELETE'])
def delete_image(id):
    conn = get_db_connection()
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
-------------------
RUN APP
-------------------
"""
if __name__ == '__main__':
    app.run(debug=True)