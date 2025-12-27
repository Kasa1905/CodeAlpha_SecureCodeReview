"""
Task 3: Secure Coding Review
Vulnerable Python Application for Security Analysis
This application intentionally contains security vulnerabilities for educational purposes.
"""

import sqlite3
import os
import hashlib
import pickle
import json
import subprocess
import requests
from flask import Flask, request, render_template_string, session


app = Flask(__name__)
app.secret_key = "hardcoded_secret_key_12345"  # VULNERABILITY: Hardcoded secret key


# VULNERABILITY: Global variable for database path
DATABASE = "users.db"


class User:
    """User management class with intentional vulnerabilities"""
    
    def __init__(self, username, password):
        self.username = username
        self.password = password  # VULNERABILITY: Storing plain text password
    
    def __repr__(self):
        return f"User({self.username}, {self.password})"


def init_database():
    """Initialize the database with vulnerable code"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # VULNERABILITY: Not using parameterized queries
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT
        )
    """)
    
    # VULNERABILITY: Test data with weak passwords
    test_users = [
        ("admin", "admin123"),  # Weak password
        ("user", "user123"),    # Weak password
        ("guest", "guest123")   # Weak password
    ]
    
    for username, password in test_users:
        # VULNERABILITY: Inserting plain text passwords
        cursor.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')")
    
    conn.commit()
    conn.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    """Login endpoint with SQL injection vulnerability"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL Injection - No parameter binding
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        print(f"Executing query: {query}")  # VULNERABILITY: Logging sensitive queries
        
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session["username"] = username
            # VULNERABILITY: Weak session management
            return "Login successful!"
        else:
            # VULNERABILITY: Information disclosure - revealing if username exists
            return f"Invalid credentials for user: {username}"
    
    # VULNERABILITY: Using dangerous template rendering
    html = '''
    <form method="POST">
        <input type="text" name="username" placeholder="Username">
        <input type="password" name="password" placeholder="Password">
        <button type="submit">Login</button>
    </form>
    '''
    return render_template_string(html)


@app.route("/api/user/<user_id>")
def get_user(user_id):
    """Get user endpoint with multiple vulnerabilities"""
    
    # VULNERABILITY: No input validation
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # VULNERABILITY: SQL Injection via parameter
    query = f"SELECT * FROM users WHERE id={user_id}"
    cursor.execute(query)
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        # VULNERABILITY: Returning sensitive data without filtering
        return {"id": user[0], "username": user[1], "password": user[2]}
    
    return {"error": "User not found"}


@app.route("/upload", methods=["POST"])
def upload_file():
    """File upload endpoint with vulnerabilities"""
    
    if "file" not in request.files:
        return "No file provided"
    
    file = request.files["file"]
    
    # VULNERABILITY: No file type validation
    if file:
        # VULNERABILITY: Insecure file path - allows directory traversal
        filename = file.filename
        file_path = os.path.join("uploads", filename)
        file.save(file_path)
        
        # VULNERABILITY: Pickle deserialization - code execution risk
        try:
            with open(file_path, "rb") as f:
                data = pickle.load(f)  # CRITICAL: Arbitrary code execution
            return f"File processed: {data}"
        except Exception as e:
            return f"Error: {e}"


@app.route("/execute", methods=["GET"])
def execute_command():
    """Command execution endpoint with critical vulnerability"""
    
    cmd = request.args.get("cmd")
    
    # VULNERABILITY: Command Injection - Directly executing user input
    result = subprocess.check_output(cmd, shell=True)  # CRITICAL: OS Command Injection
    
    return result.decode("utf-8")


@app.route("/fetch", methods=["GET"])
def fetch_data():
    """External data fetching with SSRF vulnerability"""
    
    url = request.args.get("url")
    
    # VULNERABILITY: Server-Side Request Forgery (SSRF)
    # Allows accessing internal network resources
    response = requests.get(url)  # No validation of URL
    
    return response.text


def password_hash(password):
    """Password hashing with weak algorithm"""
    
    # VULNERABILITY: Using MD5 without salt - cryptographically broken
    # VULNERABILITY: No salt - susceptible to rainbow table attacks
    return hashlib.md5(password.encode()).hexdigest()


def deserialize_user(data):
    """Deserialize user object with insecure method"""
    
    # VULNERABILITY: Pickle deserialization - arbitrary code execution
    return pickle.loads(data)


def log_user_activity(username, activity):
    """Logging function with injection vulnerability"""
    
    # VULNERABILITY: Log Injection - unsanitized user input
    log_entry = f"User: {username} | Activity: {activity}"
    
    with open("logs.txt", "a") as f:
        f.write(log_entry + "\n")  # No sanitization


def process_user_input(user_input):
    """Process user input without sanitization"""
    
    # VULNERABILITY: No input validation/sanitization
    # VULNERABILITY: Potential for XSS if used in web context
    processed = user_input.strip()
    
    # VULNERABILITY: eval() execution - arbitrary code execution
    if processed.startswith("eval:"):
        result = eval(processed[5:])  # CRITICAL: Remote Code Execution
        return result
    
    return processed


def read_config(filepath):
    """Read configuration file"""
    
    # VULNERABILITY: Path traversal - no validation of filepath
    with open(filepath, "r") as f:
        # VULNERABILITY: Insecure JSON parsing could allow code execution
        config = json.load(f)
    
    return config


if __name__ == "__main__":
    # VULNERABILITY: Debug mode enabled in production
    app.run(debug=True, host="0.0.0.0", port=5000)
