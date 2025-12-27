# CodeAlpha_SecureCodeReview Setup Guide

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Navigate to project directory
cd CodeAlpha_SecureCodeReview

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list
# Should show: flask, requests, bcrypt
```

### 2. Run the Applications

```bash
# Run VULNERABLE version (for analysis only)
python3 vulnerable_app.py
# Server runs on http://localhost:5000

# In another terminal, run SECURE version
python3 secure_app.py
# Server runs on http://localhost:5001
```

### 3. Testing the Applications

```bash
# Test with curl or Postman
curl http://localhost:5001/login \
  -d "username=admin&password=secure123"

# Test file upload
curl -F "file=@test.txt" http://localhost:5001/upload
```

---

## 📋 For Video Recording

### Script Points (10-12 minutes):

1. **Intro** (0:00-0:45)
   - Project overview
   - Why secure coding matters

2. **Vulnerability Overview** (0:45-2:00)
   - Open SECURITY_AUDIT_REPORT.md
   - Show vulnerability categories
   - Explain severity levels

3. **Vulnerable Code Walkthrough** (2:00-4:00)
   - Open vulnerable_app.py
   - Highlight SQL Injection (line ~72)
   - Show Command Injection (line ~108)
   - Point out unsafe pickle (line ~99)

4. **Attack Demonstration** (4:00-6:00)
   - Run vulnerable app
   - Show SQL injection example
   - Demonstrate command injection
   - Explain payload execution

5. **Secure Implementation** (6:00-8:00)
   - Open secure_app.py
   - Side-by-side comparison
   - Explain parameterized queries
   - Show bcrypt hashing

6. **Running Secure Version** (8:00-10:00)
   - Activate environment
   - Run secure app
   - Test with inputs
   - Show successful validation

7. **Lessons & Conclusion** (10:00-12:00)
   - Key vulnerabilities recap
   - Best practices summary
   - OWASP Top 10 connection

### Recording Tips:
- **Font size**: 16pt (code must be readable)
- **Split screen**: Show vulnerable + secure side by side
- **Cursor highlighting**: Mark vulnerable lines
- **Pause**: 3 seconds after showing code
- **Speak clearly**: Security concepts require clarity
- **Use editor diff**: VS Code's compare feature

### File Structure to Show:
```
CodeAlpha_SecureCodeReview/
├── .venv/                        (Python environment)
├── vulnerable_app.py             (24+ vulnerabilities)
├── secure_app.py                 (Secure version)
├── SECURITY_AUDIT_REPORT.md      (Detailed analysis)
├── README.md                     (Documentation)
└── requirements.txt              (flask, bcrypt, requests)
```

---

## 📚 Key Vulnerabilities to Highlight

### Top 5 Critical Issues:

1. **SQL Injection** (Line ~72-77 in vulnerable)
   ```python
   # VULNERABLE
   query = f"SELECT * FROM users WHERE username='{username}'"
   
   # SECURE
   cursor.execute("SELECT * FROM users WHERE username=?", (username,))
   ```

2. **Command Injection** (Line ~108)
   ```python
   # VULNERABLE
   result = subprocess.check_output(cmd, shell=True)
   
   # SECURE
   # Use subprocess without shell=True
   ```

3. **Unsafe Pickle** (Line ~99)
   ```python
   # VULNERABLE
   data = pickle.load(f)
   
   # SECURE
   data = json.load(f)
   ```

4. **Weak Password Hashing** (Line ~121-126)
   ```python
   # VULNERABLE
   hashlib.md5(password.encode()).hexdigest()
   
   # SECURE
   bcrypt.hashpw(password.encode(), bcrypt.gensalt(12))
   ```

5. **Hardcoded Secrets** (Line ~32)
   ```python
   # VULNERABLE
   SECRET_KEY = "hardcoded-secret-key-123"
   
   # SECURE
   SECRET_KEY = os.getenv('SECRET_KEY')
   ```

---

## 🧪 Demonstration Scenarios

### Scenario 1: SQL Injection
```bash
# Terminal 1: Run vulnerable app
python3 vulnerable_app.py

# Terminal 2: Inject SQL
curl -X POST http://localhost:5000/login \
  -d "username=admin' OR '1'='1&password=anything"

# This will bypass authentication!
```

### Scenario 2: Command Injection
```bash
# Inject command
curl "http://localhost:5000/execute?cmd=whoami%20%26%26%20id"

# Shows how commands can be executed
```

### Scenario 3: Path Traversal
```bash
# Try to access files outside upload directory
curl http://localhost:5000/download?file=../../../etc/passwd
```

---

## 📊 SECURITY_AUDIT_REPORT.md Contents

The comprehensive audit includes:

| Section | Content |
|---------|---------|
| **Executive Summary** | Overview of all vulnerabilities |
| **Severity Breakdown** | CRITICAL (5), HIGH (8), MEDIUM (8+) |
| **Vulnerability Details** | Full description of each issue |
| **Attack Examples** | How to exploit each vulnerability |
| **Remediation Steps** | How to fix each issue |
| **Compliance Impact** | PCI-DSS, GDPR violations |
| **OWASP Mapping** | Top 10 classifications |
| **Code Snippets** | Before/after comparison |

---

## ✅ Repo Checklist

- [x] Virtual environment configured
- [x] Dependencies installed (Flask, BCrypt, Requests)
- [x] Vulnerable version with 24+ vulnerabilities
- [x] Secure version with all fixes applied
- [x] Comprehensive audit report (600+ lines)
- [x] Side-by-side code comparison
- [x] Full documentation
- [x] Testing scenarios provided

---

## 🎓 Learning Outcomes

After reviewing this project, you should understand:

1. **Common Vulnerabilities**
   - SQL Injection
   - Command Injection
   - XSS/CSRF
   - Unsafe Deserialization
   - Weak Cryptography

2. **Secure Coding Practices**
   - Input validation
   - Parameterized queries
   - Password hashing with salt
   - Environment variables for secrets
   - Proper error handling

3. **Code Review Process**
   - How to identify vulnerabilities
   - Severity assessment
   - Remediation planning
   - Testing and verification

4. **Security Standards**
   - OWASP Top 10
   - PCI-DSS compliance
   - GDPR requirements
   - Secure development lifecycle

---

**Ready for Video Recording** ✅
