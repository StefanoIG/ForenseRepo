from flask import Flask, request, render_template_string, g, redirect, url_for, session, jsonify
import sqlite3
import subprocess
import os
import logging
import json
import pickle
import base64
from functools import wraps
from datetime import datetime, timedelta
import io

app = Flask(__name__)

# ⚠️ VULNERABILIDADES CRÍTICAS
app.config["DEBUG"] = True  # Debug mode activado
app.config["SECRET_KEY"] = "super_secret_key_123"  # Clave secreta débil
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config["DATABASE"] = os.path.join(BASE_DIR, "vuln.db")
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")

# Crear carpeta de uploads
if not os.path.exists(app.config["UPLOAD_FOLDER"]):
    os.makedirs(app.config["UPLOAD_FOLDER"])

# ============================
#   LOGGING DETALLADO PARA FORENSIA
# ============================
logs_dir = os.path.join(BASE_DIR, "logs")
if not os.path.exists(logs_dir):
    os.makedirs(logs_dir)

# Logger para aplicación
logging.basicConfig(
    filename=os.path.join(logs_dir, "app.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

# Logger para SQL
sql_logger = logging.getLogger("sql")
sql_handler = logging.FileHandler(os.path.join(logs_dir, "sql.log"))
sql_logger.addHandler(sql_handler)
sql_logger.setLevel(logging.INFO)

# Logger para acceso
access_logger = logging.getLogger("access")
access_handler = logging.FileHandler(os.path.join(logs_dir, "access.log"))
access_logger.addHandler(access_handler)
access_logger.setLevel(logging.INFO)

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.before_request
def log_request():
    user_id = session.get("user_id", "ANONYMOUS")
    access_logger.info(
        f"User:{user_id} | Method:{request.method} | Path:{request.path} | "
        f"IP:{request.remote_addr} | "
        f"UserAgent:{request.user_agent} | "
        f"Args:{dict(request.args)} | "
        f"Form:{dict(request.form) if request.form else 'N/A'}"
    )

@app.after_request
def add_headers(response):
    # ⚠️ Información sensible en headers
    response.headers["Server"] = "Flask/2.0.1 Python/3.9.5"
    response.headers["X-Powered-By"] = "Flask Vulnerable Lab v1.0"
    response.headers["X-Debug-Mode"] = "True"
    return response

# ============================
#    PÁGINA PRINCIPAL
# ============================
@app.route("/")
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Company E-Commerce - Admin Panel</title>
        <style>
            body { font-family: Arial; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: auto; }
            h1 { color: #333; }
            .section { background: white; padding: 20px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            a { color: #0066cc; margin-right: 15px; }
            .danger { color: red; }
            code { background: #f0f0f0; padding: 2px 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔓 Company E-Commerce Panel</h1>
            <p>Version 1.0 | Debug Mode: ON</p>
            
            <div class="section">
                <h2>User Management</h2>
                <a href="/login">Login</a>
                <a href="/register">Register</a>
                <a href="/users">List Users</a>
                <a href="/api/users">API Users</a>
            </div>
            
            <div class="section">
                <h2>Products & Orders</h2>
                <a href="/products">Products</a>
                <a href="/api/products">API Products</a>
                <a href="/orders">My Orders</a>
            </div>
            
            <div class="section">
                <h2>Vulnerabilities (For Testing)</h2>
                <a href="/sqli?user=admin">SQL Injection</a>
                <a href="/cmd?cmd=whoami">Command Injection</a>
                <a href="/file?path=app.py">Directory Traversal</a>
                <a href="/xss?msg=test">XSS Injection</a>
                <a href="/upload">File Upload</a>
                <a href="/notes">Notes (Broken Auth)</a>
                <a href="/api/search?q=test">API Search</a>
            </div>
            
            <div class="section">
                <h2>Status</h2>
                <p>Database: ✓ Connected</p>
                <p>Debug Mode: <span class="danger">✗ ENABLED</span></p>
                <p>SSL/TLS: <span class="danger">✗ DISABLED</span></p>
            </div>
        </div>
    </body>
    </html>
    """

# ============================
#    LOGIN / REGISTRO (SQLi)
# ============================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return """
        <!DOCTYPE html>
        <html>
        <head><title>Login</title></head>
        <body>
            <h2>Company Login Portal</h2>
            <form method="POST">
                <label>Username:</label><br>
                <input type="text" name="username" required><br><br>
                <label>Password:</label><br>
                <input type="password" name="password" required><br><br>
                <button type="submit">Login</button>
            </form>
            <p><strong>Test Credentials:</strong></p>
            <ul>
                <li>admin / Password123!</li>
                <li>jsmith / Smith2024!</li>
                <li><code>' OR '1'='1</code> (SQLi)</li>
            </ul>
        </body>
        </html>
        """

    username = request.form.get("username", "")
    password = request.form.get("password", "")
    
    # ⚠️ SQL INJECTION - Construcción directa de query
    query = f"SELECT id, username, email, role FROM users WHERE username='{username}' AND password='{password}'"
    sql_logger.info(f"LOGIN_ATTEMPT | Query: {query}")
    
    db = get_db()
    cur = db.cursor()
    
    try:
        cur.execute(query)
        user = cur.fetchone()
        
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return f"""
            <h2>✓ Login Successful!</h2>
            <p>Welcome <strong>{user['username']}</strong> ({user['role']})</p>
            <p>Email: {user['email']}</p>
            <a href="/dashboard">Go to Dashboard</a>
            """
        else:
            return "<h2>✗ Invalid Credentials</h2><a href='/login'>Try Again</a>"
    except Exception as e:
        return f"<h2>Database Error:</h2><pre>{str(e)}</pre><p>Query: <code>{query}</code></p>"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return """
        <!DOCTYPE html>
        <html>
        <head><title>Register</title></head>
        <body>
            <h2>Create New Account</h2>
            <form method="POST">
                <label>Username:</label><br>
                <input type="text" name="username" required><br><br>
                <label>Email:</label><br>
                <input type="email" name="email" required><br><br>
                <label>Full Name:</label><br>
                <input type="text" name="fullname" required><br><br>
                <label>Password:</label><br>
                <input type="password" name="password" required><br><br>
                <button type="submit">Register</button>
            </form>
        </body>
        </html>
        """
    
    username = request.form.get("username", "")
    email = request.form.get("email", "")
    fullname = request.form.get("fullname", "")
    password = request.form.get("password", "")
    
    # ⚠️ SQL INJECTION en INSERT
    query = f"""INSERT INTO users (username, email, fullname, password, created_at) 
                VALUES ('{username}', '{email}', '{fullname}', '{password}', datetime('now'))"""
    
    sql_logger.info(f"REGISTER_ATTEMPT | Username: {username} | Query: {query}")
    
    db = get_db()
    cur = db.cursor()
    
    try:
        cur.execute(query)
        db.commit()
        return "<h2>✓ Account Created!</h2><a href='/login'>Login Now</a>"
    except Exception as e:
        return f"<h2>Error:</h2><pre>{str(e)}</pre>"

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return "<h2>Access Denied</h2><a href='/login'>Login First</a>"
    
    return f"""
    <h2>Welcome {session.get('username')}</h2>
    <p>Role: {session.get('role')}</p>
    <ul>
        <li><a href="/notes">My Notes</a></li>
        <li><a href="/orders">My Orders</a></li>
        <li><a href="/profile">My Profile</a></li>
        <li><a href="/logout">Logout</a></li>
    </ul>
    """

@app.route("/logout")
def logout():
    session.clear()
    return "<h2>Logged out</h2><a href='/login'>Login Again</a>"

# ============================
#    USERS & PRODUCTS (SQLi)
# ============================
@app.route("/users")
def users():
    # ⚠️ SQLi en búsqueda
    search = request.args.get("search", "")
    
    if search:
        query = f"SELECT id, username, email, role FROM users WHERE username LIKE '%{search}%' OR email LIKE '%{search}%'"
        sql_logger.info(f"USERS_SEARCH | Query: {query}")
    else:
        query = "SELECT id, username, email, role FROM users LIMIT 50"
    
    db = get_db()
    cur = db.cursor()
    
    try:
        cur.execute(query)
        users = cur.fetchall()
        
        html = "<h2>User Directory</h2>"
        html += """
        <form method="GET">
            <input type="text" name="search" placeholder="Search users...">
            <button type="submit">Search</button>
        </form>
        <table border="1" cellpadding="10">
            <tr><th>ID</th><th>Username</th><th>Email</th><th>Role</th></tr>
        """
        
        for user in users:
            html += f"<tr><td>{user['id']}</td><td>{user['username']}</td><td>{user['email']}</td><td>{user['role']}</td></tr>"
        
        html += "</table>"
        return html
    except Exception as e:
        return f"<h2>Error:</h2><pre>{str(e)}</pre><p>Query: <code>{query}</code></p>"

@app.route("/products")
def products():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name, description, price, stock FROM products")
    products_list = cur.fetchall()
    
    html = "<h2>Products Catalog</h2><table border='1' cellpadding='10'>"
    html += "<tr><th>ID</th><th>Name</th><th>Description</th><th>Price</th><th>Stock</th></tr>"
    
    for p in products_list:
        html += f"<tr><td>{p['id']}</td><td>{p['name']}</td><td>{p['description']}</td><td>${p['price']}</td><td>{p['stock']}</td></tr>"
    
    html += "</table>"
    return html

# ============================
#    SQL INJECTION SIMPLE
# ============================
@app.route("/sqli")
def sqli():
    # ⚠️ SQL INJECTION - Construcción directa de query
    user = request.args.get("user", "")
    
    query = f"SELECT id, username, password, email FROM users WHERE username = '{user}'"
    sql_logger.info(f"SQLI_ATTEMPT | User param: {user} | Query: {query}")
    
    db = get_db()
    cur = db.cursor()
    
    try:
        cur.execute(query)
        rows = cur.fetchall()
        
        html = f"<h2>SQL Injection Demo</h2>"
        html += f"<p><strong>User Parameter:</strong> {user}</p>"
        html += f"<p><strong>Query:</strong> <code>{query}</code></p>"
        html += f"<h3>Results:</h3>"
        
        if rows:
            html += "<table border='1' cellpadding='10'>"
            html += "<tr><th>ID</th><th>Username</th><th>Password</th><th>Email</th></tr>"
            for row in rows:
                html += f"<tr><td>{row['id']}</td><td>{row['username']}</td><td>{row['password']}</td><td>{row['email']}</td></tr>"
            html += "</table>"
        else:
            html += "<p>No results found</p>"
        
        html += """
        <h3>Try these payloads:</h3>
        <ul>
            <li><a href="/sqli?user=admin">admin</a></li>
            <li><a href="/sqli?user=' OR '1'='1">admin' OR '1'='1</a></li>
            <li><a href="/sqli?user=' OR 1=1 --">admin' OR 1=1 --</a></li>
            <li><a href="/sqli?user=admin' --">admin' --</a></li>
        </ul>
        """
        
        return html
    except Exception as e:
        return f"<h2>Database Error:</h2><pre>{str(e)}</pre><p>Query: <code>{query}</code></p>"

@app.route("/orders")
def orders():
    if "user_id" not in session:
        return "<h2>Login Required</h2>"
    
    # ⚠️ SQLi - Sin validación de user_id
    user_id = session["user_id"]
    query = f"SELECT id, product_id, quantity, total_price, status FROM orders WHERE user_id={user_id}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute(query)
    orders_list = cur.fetchall()
    
    html = "<h2>My Orders</h2><table border='1' cellpadding='10'>"
    html += "<tr><th>Order ID</th><th>Product ID</th><th>Qty</th><th>Total</th><th>Status</th></tr>"
    
    for order in orders_list:
        html += f"<tr><td>{order['id']}</td><td>{order['product_id']}</td><td>{order['quantity']}</td><td>${order['total_price']}</td><td>{order['status']}</td></tr>"
    
    html += "</table>"
    return html

# ============================
#    BROKEN AUTHENTICATION
# ============================
@app.route("/notes")
def notes():
    # ⚠️ BROKEN AUTHENTICATION - Sin validación real
    user_id = request.args.get("user_id", session.get("user_id", 1))
    
    # ⚠️ SQLi en notes
    query = f"SELECT id, title, content FROM notes WHERE user_id={user_id}"
    sql_logger.info(f"NOTES_ACCESS | User: {user_id} | Query: {query}")
    
    db = get_db()
    cur = db.cursor()
    cur.execute(query)
    notes_list = cur.fetchall()
    
    html = f"<h2>Notes for User {user_id}</h2>"
    
    for note in notes_list:
        html += f"<div style='border:1px solid #ccc; padding:10px; margin:5px;'>"
        html += f"<h3>{note['title']}</h3>"
        html += f"<p>{note['content']}</p>"
        html += "</div>"
    
    html += """
    <h3>Try accessing other users' notes:</h3>
    <ul>
        <li><a href="/notes?user_id=1">User 1 Notes</a></li>
        <li><a href="/notes?user_id=2">User 2 Notes</a></li>
        <li><a href="/notes?user_id=3">User 3 Notes</a></li>
        <li><a href="/notes?user_id=4">User 4 Notes</a></li>
    </ul>
    """
    return html

@app.route("/profile")
def profile():
    # ⚠️ IDOR - Insecure Direct Object Reference
    user_id = request.args.get("id", session.get("user_id", 1))
    
    query = f"SELECT id, username, email, fullname, role FROM users WHERE id={user_id}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute(query)
    user = cur.fetchone()
    
    if user:
        return f"""
        <h2>User Profile</h2>
        <p>ID: {user['id']}</p>
        <p>Username: {user['username']}</p>
        <p>Email: {user['email']}</p>
        <p>Full Name: {user['fullname']}</p>
        <p>Role: {user['role']}</p>
        <a href="/profile?id=1">View User 1</a> |
        <a href="/profile?id=2">View User 2</a> |
        <a href="/profile?id=3">View User 3</a>
        """
    return "<h2>User not found</h2>"

# ============================
#    FILE UPLOAD (VULNERABLES)
# ============================
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "GET":
        return """
        <!DOCTYPE html>
        <html>
        <head><title>File Upload</title></head>
        <body>
            <h2>Upload File</h2>
            <form method="POST" enctype="multipart/form-data">
                <input type="file" name="file" required>
                <button type="submit">Upload</button>
            </form>
            <p>Note: No file type validation!</p>
        </body>
        </html>
        """
    
    # ⚠️ SIN VALIDACIÓN DE ARCHIVO
    file = request.files.get("file")
    if file:
        filename = file.filename
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        
        logging.info(f"FILE_UPLOADED | File: {filename} | Path: {filepath}")
        
        return f"""
        <h2>✓ File Uploaded!</h2>
        <p>Filename: {filename}</p>
        <p>Path: {filepath}</p>
        <a href="/uploads/{filename}">Download File</a>
        """
    
    return "<h2>Error uploading file</h2>"

@app.route("/uploads/<filename>")
def serve_upload(filename):
    # ⚠️ DIRECTORY TRAVERSAL
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    
    try:
        with open(filepath, "r") as f:
            return f"<pre>{f.read()}</pre>"
    except:
        return "<h2>File not found</h2>"

# ============================
#    DIRECTORY TRAVERSAL / FILE READ
# ============================
@app.route("/file")
def read_file():
    # ⚠️ DIRECTORY TRAVERSAL SIN VALIDACIÓN
    path = request.args.get("path", "app.py")
    logging.info(f"FILE_READ_ATTEMPT | Path: {path}")
    
    try:
        # Convertir a ruta absoluta desde la carpeta base
        full_path = os.path.join(BASE_DIR, path)
        
        with open(full_path, "r") as f:
            content = f.read()
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>File Viewer</title></head>
        <body>
            <h2>File Viewer</h2>
            <p><strong>File Path:</strong> {path}</p>
            <p><strong>Full Path:</strong> {full_path}</p>
            <h3>Content:</h3>
            <pre style="background:#f0f0f0; padding:10px; overflow-x:auto;">{content}</pre>
            
            <h3>Try accessing other files:</h3>
            <ul>
                <li><a href="/file?path=app.py">View app.py</a></li>
                <li><a href="/file?path=init_db.py">View init_db.py</a></li>
                <li><a href="/file?path=requirements.txt">View requirements.txt</a></li>
                <li><a href="/file?path=logs/app.log">View logs/app.log</a></li>
                <li><a href="/file?path=logs/sql.log">View logs/sql.log</a></li>
                <li><a href="/file?path=logs/access.log">View logs/access.log</a></li>
            </ul>
        </body>
        </html>
        """
    except Exception as e:
        return f"""
        <h2>Error reading file:</h2>
        <pre>{str(e)}</pre>
        <p>Requested path: <code>{path}</code></p>
        """

# ============================
#    COMMAND INJECTION
# ============================
@app.route("/cmd")
def cmd():
    # ⚠️ COMMAND INJECTION CRÍTICA
    cmd = request.args.get("cmd", "whoami")
    logging.info(f"COMMAND_EXECUTION | CMD: {cmd}")
    
    output = subprocess.getoutput(cmd)
    return f"""
    <h2>Command Execution</h2>
    <p><strong>Command:</strong> {cmd}</p>
    <h3>Output:</h3>
    <pre>{output}</pre>
    <a href="/cmd?cmd=whoami">whoami</a> |
    <a href="/cmd?cmd=dir">dir</a> |
    <a href="/cmd?cmd=ipconfig">ipconfig</a>
    """

# ============================
#    XSS INJECTION
# ============================
@app.route("/xss")
def xss():
    # ⚠️ XSS REFLEJADA SIN ESCAPAR
    msg = request.args.get("msg", "hola")
    logging.info(f"XSS_ATTEMPT | Message: {msg}")
    
    template = f"""
    <!DOCTYPE html>
    <html>
    <head><title>XSS Demo</title></head>
    <body>
        <h2>Message Echo</h2>
        <div style="border:1px solid red; padding:10px;">
            {msg}
        </div>
        <p>Try: ?msg=&lt;script&gt;alert('XSS')&lt;/script&gt;</p>
    </body>
    </html>
    """
    return render_template_string(template)

# ============================
#    API REST (VULNERABLE)
# ============================
@app.route("/api/users", methods=["GET"])
def api_users():
    # ⚠️ SIN AUTENTICACIÓN
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, username, email, role FROM users")
    users = cur.fetchall()
    
    return jsonify([dict(u) for u in users])

@app.route("/api/products", methods=["GET"])
def api_products():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM products")
    products = cur.fetchall()
    
    return jsonify([dict(p) for p in products])

@app.route("/api/search", methods=["GET"])
def api_search():
    # ⚠️ SQLi EN API
    q = request.args.get("q", "")
    query = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
    sql_logger.info(f"API_SEARCH | Query: {query}")
    
    db = get_db()
    cur = db.cursor()
    
    try:
        cur.execute(query)
        results = cur.fetchall()
        return jsonify([dict(r) for r in results])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/user/<int:user_id>", methods=["GET"])
def api_user(user_id):
    # ⚠️ IDOR - Sin validación
    query = f"SELECT id, username, email, fullname, role FROM users WHERE id={user_id}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute(query)
    user = cur.fetchone()
    
    if user:
        return jsonify(dict(user))
    return jsonify({"error": "User not found"}), 404

# ============================
#    INSECURE DESERIALIZATION
# ============================
@app.route("/deserialize", methods=["POST"])
def deserialize():
    # ⚠️ INSECURE DESERIALIZATION
    data = request.form.get("data", "")
    
    try:
        # Decodificar base64 y deserializar
        decoded = base64.b64decode(data)
        obj = pickle.loads(decoded)
        return f"<h2>Deserialized Object:</h2><pre>{obj}</pre>"
    except Exception as e:
        return f"<h2>Error:</h2><pre>{str(e)}</pre>"

# ============================
#    INFORMATION DISCLOSURE
# ============================
@app.route("/config")
def config():
    # ⚠️ EXPOSICIÓN DE INFORMACIÓN SENSIBLE
    return f"""
    <h2>System Configuration</h2>
    <pre>
DEBUG_MODE: {app.config['DEBUG']}
SECRET_KEY: {app.config['SECRET_KEY']}
DATABASE: {app.config['DATABASE']}
UPLOAD_FOLDER: {app.config['UPLOAD_FOLDER']}
    </pre>
    """

@app.errorhandler(404)
def not_found(e):
    # ⚠️ Stack trace expuesto
    return f"<h2>404 Not Found</h2><pre>{str(e)}</pre>", 404

@app.errorhandler(500)
def server_error(e):
    # ⚠️ Errores detallados expuestos
    return f"<h2>500 Internal Server Error</h2><pre>{str(e)}</pre>", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
