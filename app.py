from flask import Flask, render_template, request, jsonify
import psycopg2
from pgvector.psycopg2 import register_vector
from werkzeug.utils import secure_filename
import os
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = 'cognivault-secret-key'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database connection string
DB_URL = "postgresql://postgres:root@localhost:5433/cognivault"

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    """Create and return a database connection"""
    try:
        conn = psycopg2.connect(DB_URL)
        register_vector(conn)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def get_embedding_by_filename(conn, filename):
    """Retrieve embedding for a given filename"""
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT embedding FROM media WHERE filename = %s",
            (filename,)
        )
        result = cur.fetchone()
        cur.close()
        if result:
            return result[0]
        return None
    except Exception as e:
        print(f"Error retrieving embedding: {e}")
        return None

def search_similar_media(conn, query_embedding, limit=5):
    """Find top N most similar media items"""
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT filename, type, uploaded_at
            FROM media
            ORDER BY embedding <-> %s::vector
            LIMIT %s
            """,
            (query_embedding, limit)
        )
        results = cur.fetchall()
        cur.close()
        return results
    except Exception as e:
        print(f"Error performing similarity search: {e}")
        return []

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM media")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        return jsonify({'total_files': count})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['POST'])
def search():
    """Handle similarity search request"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    
    # Get filename
    filename = secure_filename(file.filename)
    
    # Save file temporarily
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Get database connection
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        # Get embedding for the filename
        query_embedding = get_embedding_by_filename(conn, filename)
        
        if query_embedding is None:
            conn.close()
            return jsonify({'error': f'No embedding found for filename: {filename}'}), 404
        
        # Perform similarity search
        similar_items = search_similar_media(conn, query_embedding, limit=5)
        
        # Format results
        results = []
        for item in similar_items:
            results.append({
                'filename': item[0],
                'type': item[1],
                'uploaded_at': item[2].strftime('%Y-%m-%d %H:%M:%S') if item[2] else None
            })
        
        conn.close()
        
        return jsonify({
            'success': True,
            'query_filename': filename,
            'results': results,
            'count': len(results)
        })
    
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
