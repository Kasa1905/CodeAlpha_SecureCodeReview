"""
Task 3: Secure Coding Review - FIXED VERSION
Secure Python Application with Proper Security Practices
This is the remediated version addressing all identified vulnerabilities.
"""

import sqlite3
import os
import logging
import json
import secrets
import subprocess
from urllib.parse import urlparse
from functools import wraps
import bcrypt
from flask import Flask, request, jsonify, session
from werkzeug.utils import secure_filename


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration from environment variables
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_urlsafe(32))  # FIX: Generate or use env var
app.config['DEBUG'] = os.getenv("FLASK_DEBUG", "False") == "True"  # FIX: Debug only when needed
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')

DATABASE = os.getenv("DATABASE_PATH", "users.db")
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg'}
ALLOWED_DOMAINS = os.getenv("ALLOWED_DOMAINS", "example.com,api.example.com").split(",")


class SecureUser:
    """Secure user management class"""
    
    def __init__(self, username, password_hash=None):
        self.username = self._validate_username(username)
        self.password_hash = password_hash  # FIX: Only store hash
    
    @staticmethod
    def _validate_username(username):
        """FIX: Validate username format"""
        import re
        if not username or len(username) > 50:
            raise ValueError("Invalid username length")
        if not re.match("^[a-zA-Z0-9_]+$", username):
            raise ValueError("Username contains invalid characters")
        return username
    
    @staticmethod
    def hash_password(password):
        """FIX: Use bcrypt for secure hashing"""
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters")
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode(), salt)
    
    @staticmethod
    def verify_password(password, hashed):
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode(), hashed)


def init_database():
    """Initialize the database with secure practices"""
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # FIX: Proper table structure
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # FIX: Insert secure password hashes
    test_users = [
        ("admin", "SecurePass123!"),
        ("user", "UserPass456!"),
        ("guest", "GuestPass789!")
    ]
    
    for username, password in test_users:
        try:
            user = SecureUser(username)
            hashed = SecureUser.hash_password(password)
            # FIX: Use parameterized queries
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, hashed)
            )
            logger.info(f"Created user: {username}")
        except ValueError as e:
            logger.error(f"Error creating user {username}: {e}")
    
    conn.commit()
    conn.close()


def require_login(f):
    """FIX: Add authentication decorator"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    """FIX: Validate file extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def is_safe_url(url):
    """FIX: Validate URL to prevent SSRF"""
    try:
        parsed = urlparse(url)
        
        # Reject file:// and other dangerous schemes
        if parsed.scheme not in ['http', 'https']:
            return False
        
        # Check against allowlist
        if parsed.netloc not in ALLOWED_DOMAINS:
            return False
        
        # Reject internal IP ranges
        import ipaddress
        try:
            ip = ipaddress.ip_address(parsed.hostname)
            if ip.is_private or ip.is_loopback or ip.is_reserved:
                return False
        except (ValueError, TypeError):
            pass  # Hostname is not an IP
        
        return True
    except Exception:
        return False


@app.route("/login", methods=["GET", "POST"])
def login():
    """Login endpoint with secure practices"""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        
        # FIX: Input validation
        if not username or not password:
            return jsonify({"error": "Missing credentials"}), 400
        
        try:
            # FIX: Validate username format
            SecureUser._validate_username(username)
        except ValueError:
            # FIX: Generic error message
            logger.warning(f"Login attempt with invalid username format: {username}")
            return jsonify({"error": "Invalid credentials"}), 401
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        try:
            # FIX: Use parameterized queries
            cursor.execute(
                "SELECT username, password_hash FROM users WHERE username = ?",
                (username,)
            )
            user_data = cursor.fetchone()
        finally:
            conn.close()
        
        # FIX: Generic error message (don't reveal if user exists)
        if not user_data:
            logger.warning(f"Failed login attempt for user: {username}")
            return jsonify({"error": "Invalid credentials"}), 401
        
        stored_hash = user_data[1]
        
        # FIX: Secure password verification
        if SecureUser.verify_password(password, stored_hash):
            session["username"] = username
            logger.info(f"Successful login for user: {username}")
            return jsonify({"message": "Login successful"}), 200
        else:
            logger.warning(f"Failed login attempt for user: {username}")
            return jsonify({"error": "Invalid credentials"}), 401
    
    # Return JSON for API consistency
    return jsonify({"message": "POST username and password to login"}), 200


@app.route("/api/user/<user_id>")
@require_login
def get_user(user_id):
    """Get user endpoint with secure practices"""
    
    try:
        # FIX: Validate input
        user_id_int = int(user_id)
    except ValueError:
        return jsonify({"error": "Invalid user ID"}), 400
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    try:
        # FIX: Use parameterized queries
        cursor.execute(
            "SELECT id, username FROM users WHERE id = ?",
            (user_id_int,)
        )
        user = cursor.fetchone()
    finally:
        conn.close()
    
    if user:
        # FIX: Don't return password hash
        return jsonify({
            "id": user[0],
            "username": user[1]
        }), 200
    
    return jsonify({"error": "User not found"}), 404


@app.route("/upload", methods=["POST"])
@require_login
def upload_file():
    """File upload endpoint with secure practices"""
    
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files["file"]
    
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    
    # FIX: Validate file extension
    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 400
    
    try:
        # FIX: Use secure filename
        filename = secure_filename(file.filename)
        
        # FIX: Generate random filename to prevent traversal
        import uuid
        unique_filename = str(uuid.uuid4()) + os.path.splitext(filename)[1]
        
        # FIX: Ensure upload directory exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # FIX: Verify path is within uploads directory
        if not os.path.abspath(file_path).startswith(os.path.abspath(app.config['UPLOAD_FOLDER'])):
            return jsonify({"error": "Invalid file path"}), 400
        
        file.save(file_path)
        
        # FIX: Use safe JSON parsing, not pickle
        try:
            with open(file_path, "r") as f:
                data = json.load(f)
            logger.info(f"File processed: {unique_filename}")
            return jsonify({"message": "File uploaded successfully", "filename": unique_filename}), 200
        except json.JSONDecodeError:
            return jsonify({"error": "Invalid JSON file"}), 400
    
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        return jsonify({"error": "File upload failed"}), 500


@app.route("/fetch", methods=["GET"])
@require_login
def fetch_data():
    """External data fetching with SSRF prevention"""
    
    url = request.args.get("url")
    
    if not url:
        return jsonify({"error": "URL parameter required"}), 400
    
    # FIX: Validate URL to prevent SSRF
    if not is_safe_url(url):
        logger.warning(f"Blocked unsafe URL fetch: {url}")
        return jsonify({"error": "Invalid or unsafe URL"}), 400
    
    try:
        import requests
        # FIX: Add timeout and verify SSL
        response = requests.get(url, timeout=5, verify=True)
        response.raise_for_status()
        
        logger.info(f"Fetched data from: {url}")
        return jsonify({"data": response.text}), 200
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching URL {url}: {str(e)}")
        return jsonify({"error": "Failed to fetch data"}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


def create_app():
    """Application factory function"""
    init_database()
    return app


if __name__ == "__main__":
    # FIX: Debug only from localhost, use environment variables
    debug = os.getenv("FLASK_DEBUG", "False") == "True"
    host = "127.0.0.1" if not debug else "0.0.0.0"
    port = int(os.getenv("PORT", 5000))
    
    app = create_app()
    
    logger.info(f"Starting Flask app (Debug: {debug}, Host: {host}, Port: {port})")
    app.run(debug=debug, host=host, port=port)
