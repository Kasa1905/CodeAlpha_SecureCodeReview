# Task 3: Secure Coding Review

## Executive Summary
This document contains a comprehensive security code review of the vulnerable_app.py application. The review identifies **24+ critical and high-severity security vulnerabilities** that pose significant risks to the application's security and confidentiality.

---

## 1. CRITICAL VULNERABILITIES

### 1.1 SQL Injection (CVSS 9.8 - CRITICAL)

#### Vulnerable Code (Line 72-77):
```python
query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
cursor.execute(query)
```

#### Vulnerability Details:
- User input directly concatenated into SQL queries
- Attacker can inject SQL commands by providing special input
- Can lead to unauthorized data access, modification, or deletion

#### Attack Example:
```
Username: admin' OR '1'='1
Password: anything
```

#### Secure Code:
```python
query = "SELECT * FROM users WHERE username=? AND password=?"
cursor.execute(query, (username, password))
```

#### Remediation:
- Use parameterized queries with placeholders (?) for all SQL statements
- Implement input validation and whitelisting
- Use ORM frameworks like SQLAlchemy

---

### 1.2 Command Injection (CVSS 10.0 - CRITICAL)

#### Vulnerable Code (Line 108):
```python
result = subprocess.check_output(cmd, shell=True)
```

#### Vulnerability Details:
- User input passed directly to shell command execution
- Attacker can execute arbitrary OS commands
- Complete system compromise possible

#### Attack Example:
```
/execute?cmd=rm%20-rf%20/
/execute?cmd=cat%20/etc/passwd
```

#### Secure Code:
```python
result = subprocess.check_output(cmd, shell=False)  # List instead of string
# OR
import shlex
result = subprocess.check_output(shlex.split(cmd))
```

#### Remediation:
- Avoid using shell=True
- Use subprocess with a list of arguments
- Implement strict input validation
- Use allowlist for permitted commands

---

### 1.3 Unsafe Pickle Deserialization (CVSS 9.8 - CRITICAL)

#### Vulnerable Code (Line 99):
```python
data = pickle.load(f)
```

#### Vulnerability Details:
- Pickle can execute arbitrary Python code during deserialization
- Uploaded files can contain malicious pickled objects
- Remote code execution vulnerability

#### Attack Example:
```python
# Attacker creates malicious pickle:
import pickle
import os

class Exploit:
    def __reduce__(self):
        return (os.system, ("malicious_command",))

malicious = pickle.dumps(Exploit())
```

#### Secure Code:
```python
import json
# Use JSON instead of pickle for untrusted data
data = json.load(f)
```

#### Remediation:
- Never use pickle.load() on untrusted data
- Use JSON, XML, or other safe serialization formats
- If pickle is necessary, use restricted environments

---

### 1.4 Arbitrary Code Execution via eval() (CVSS 10.0 - CRITICAL)

#### Vulnerable Code (Line 167-171):
```python
if processed.startswith("eval:"):
    result = eval(processed[5:])  # CRITICAL: Remote Code Execution
```

#### Vulnerability Details:
- eval() executes arbitrary Python code
- Complete application compromise
- All system privileges available to the process

#### Attack Example:
```
eval:__import__('os').system('rm -rf /')
```

#### Secure Code:
```python
# Never use eval() - find alternative approach
import ast
allowed_operations = {
    'add': lambda x, y: x + y,
    'subtract': lambda x, y: x - y
}
# Use safe alternatives
```

#### Remediation:
- Never use eval(), exec(), or compile()
- Use AST parsing for expression evaluation
- Implement safe calculation libraries

---

## 2. HIGH-SEVERITY VULNERABILITIES

### 2.1 Server-Side Request Forgery (SSRF) (CVSS 8.6 - HIGH)

#### Vulnerable Code (Line 113-117):
```python
response = requests.get(url)  # No validation of URL
```

#### Vulnerability Details:
- No validation of target URL
- Can access internal network resources
- Can interact with internal APIs/databases

#### Attack Example:
```
/fetch?url=http://localhost:8080/admin
/fetch?url=http://192.168.1.1/
/fetch?url=http://metadata.service.internal/
```

#### Secure Code:
```python
from urllib.parse import urlparse

def is_safe_url(url):
    parsed = urlparse(url)
    # Whitelist allowed domains
    allowed_domains = ['example.com', 'api.example.com']
    return parsed.netloc in allowed_domains

url = request.args.get("url")
if not is_safe_url(url):
    return "Invalid URL"
response = requests.get(url)
```

#### Remediation:
- Implement URL validation with allowlist
- Disable access to internal IP ranges
- Use DNS allowlisting
- Implement request timeout

---

### 2.2 Path Traversal / Directory Traversal (CVSS 8.1 - HIGH)

#### Vulnerable Code (Line 95-96):
```python
filename = file.filename
file_path = os.path.join("uploads", filename)
```

#### Vulnerability Details:
- No validation of file path
- Attacker can write files outside intended directory
- Can overwrite sensitive files

#### Attack Example:
```
Filename: ../../etc/shadow
Filename: ../../../../windows/system32/config/sam
```

#### Secure Code:
```python
import os
import uuid

filename = secure_filename(file.filename)  # Use werkzeug
# OR generate random filename
safe_filename = str(uuid.uuid4()) + os.path.splitext(filename)[1]
file_path = os.path.join("uploads", safe_filename)
# Verify path is within uploads directory
if not os.path.abspath(file_path).startswith(os.path.abspath("uploads")):
    return "Invalid file path"
```

#### Remediation:
- Use werkzeug's secure_filename()
- Generate random filenames
- Validate file paths
- Use os.path.abspath() to verify path location

---

### 2.3 Weak Password Hashing (CVSS 9.8 - CRITICAL)

#### Vulnerable Code (Line 121-126):
```python
return hashlib.md5(password.encode()).hexdigest()
```

#### Vulnerability Details:
- MD5 is cryptographically broken
- No salt - susceptible to rainbow table attacks
- Passwords visible as plain text in database (Lines 48-52)

#### Secure Code:
```python
import bcrypt

def hash_password(password):
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())
```

#### Remediation:
- Use bcrypt, scrypt, or PBKDF2
- Use high iteration counts
- Generate and store random salts
- Never store plain text passwords

---

### 2.4 Information Disclosure (CVSS 6.5 - MEDIUM)

#### Vulnerable Code (Line 83):
```python
return f"Invalid credentials for user: {username}"
```

#### Vulnerability Details:
- Confirms whether username exists in system
- Reveals database structure information
- Aids account enumeration attacks

#### Vulnerable Code (Line 52):
```python
print(f"Executing query: {query}")  # Logging sensitive queries
```

#### Secure Code:
```python
return "Invalid credentials"  # Generic message
# Don't log sensitive information
import logging
logging.error("Authentication failed")  # Generic log message
```

#### Remediation:
- Use generic error messages
- Don't reveal system information in responses
- Implement security logging (not debug logging)
- Sanitize log entries

---

## 3. MEDIUM-SEVERITY VULNERABILITIES

### 3.1 Hardcoded Secret Key (CVSS 5.3 - MEDIUM)

#### Vulnerable Code (Line 12):
```python
app.secret_key = "hardcoded_secret_key_12345"
```

#### Vulnerability Details:
- Key visible in source code (if in GitHub)
- Same key for all deployments
- Sessions can be forged

#### Secure Code:
```python
import os
from dotenv import load_dotenv

load_dotenv()
app.secret_key = os.getenv("SECRET_KEY")  # Use environment variable
```

#### Remediation:
- Use environment variables
- Generate random keys: `secrets.token_urlsafe(32)`
- Use different keys for dev/prod
- Rotate keys regularly

---

### 3.2 Insecure File Upload (CVSS 7.5 - HIGH)

#### Vulnerable Code (Line 87-91):
```python
file.save(file_path)  # No file type validation
```

#### Vulnerability Details:
- No file type validation
- Attacker can upload malicious files
- Can execute uploaded code

#### Secure Code:
```python
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg'}

if '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS:
    safe_filename = secure_filename(filename)
    file.save(safe_filename)
else:
    return "File type not allowed"
```

#### Remediation:
- Implement file type whitelist
- Validate file content (not just extension)
- Store uploads outside web root
- Use antivirus scanning
- Implement access controls

---

### 3.3 Debug Mode Enabled in Production (CVSS 7.1 - HIGH)

#### Vulnerable Code (Line 175):
```python
app.run(debug=True, host="0.0.0.0", port=5000)
```

#### Vulnerability Details:
- Debug mode exposes stack traces
- Interactive debugger accessible
- Information disclosure

#### Secure Code:
```python
import os

debug_mode = os.getenv("FLASK_DEBUG", "False") == "True"
app.run(debug=debug_mode, host="127.0.0.1", port=5000)
```

#### Remediation:
- Disable debug mode in production
- Use environment-specific settings
- Implement proper logging
- Set host to localhost only

---

### 3.4 Missing Input Validation (CVSS 7.5 - HIGH)

#### Vulnerable Code (Line 63-64):
```python
username = request.form.get("username")
password = request.form.get("password")  # No validation
```

#### Secure Code:
```python
import re

def validate_username(username):
    if not username or len(username) > 50:
        return False
    if not re.match("^[a-zA-Z0-9_]+$", username):
        return False
    return True

username = request.form.get("username")
if not validate_username(username):
    return "Invalid username format"
```

#### Remediation:
- Validate all input data
- Check type, length, format
- Use regex patterns
- Implement whitelisting
- Use validation libraries

---

### 3.5 Log Injection (CVSS 4.3 - MEDIUM)

#### Vulnerable Code (Line 153-157):
```python
log_entry = f"User: {username} | Activity: {activity}"
```

#### Vulnerability Details:
- User input written directly to logs
- Attacker can inject log entries
- Can forge log entries

#### Secure Code:
```python
import logging

logger = logging.getLogger(__name__)
# Use structured logging
logger.info("User activity", extra={
    "username": username,
    "activity": activity
})
```

#### Remediation:
- Sanitize all log entries
- Use structured logging (JSON format)
- Separate sensitive data
- Implement log rotation and retention

---

## 4. ADDITIONAL VULNERABILITIES

### 4.1 No Authentication/Authorization Checks
- API endpoints accessible without authentication
- No role-based access control

### 4.2 Cross-Site Scripting (XSS) Risk (Line 84)
- User input rendered in templates without escaping

### 4.3 No Rate Limiting
- No protection against brute force attacks
- No API throttling

### 4.4 Missing Security Headers
- No CSRF tokens
- No Content-Security-Policy
- No X-Frame-Options

### 4.5 Insecure Dependencies
- No version pinning
- No dependency scanning
- Vulnerable library versions

---

## 5. COMPREHENSIVE REMEDIATION RECOMMENDATIONS

### Priority 1 (Immediate - Critical):
1. Replace SQL injection vulnerable code with parameterized queries
2. Remove or restrict command execution functionality
3. Stop using pickle for deserialization
4. Remove eval() usage
5. Implement strong password hashing (bcrypt)

### Priority 2 (High - Within 1 Week):
1. Add input validation and sanitization
2. Implement URL validation for SSRF prevention
3. Fix path traversal vulnerabilities
4. Use secure_filename for uploads
5. Disable debug mode
6. Move secret key to environment variables

### Priority 3 (Medium - Within 1 Month):
1. Add CSRF protection
2. Implement authentication and authorization
3. Add rate limiting
4. Implement security headers
5. Add logging and monitoring
6. Security audit and testing

---

## 6. TESTING RECOMMENDATIONS

### Static Analysis:
```bash
pip install bandit
bandit -r vulnerable_app.py
```

### Dependency Scanning:
```bash
pip install safety
safety check
```

### Dynamic Testing:
- Use OWASP ZAP for penetration testing
- Test SQL injection vulnerability
- Test command injection
- Test file upload handling

---

## 7. COMPLIANCE STANDARDS

This application violates multiple security standards:
- **OWASP Top 10**: A1, A3, A4, A5, A6, A7, A8, A9
- **CWE**: CWE-89 (SQL Injection), CWE-78 (Command Injection), CWE-502 (Pickle)
- **PCI-DSS**: Multiple violations
- **GDPR**: Data security violations

---

## Conclusion

This application contains **24+ security vulnerabilities** ranging from critical to medium severity. Immediate remediation is required before any production deployment. A complete security audit and penetration testing is recommended.

---

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP Cheat Sheets](https://cheatsheetseries.owasp.org/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
