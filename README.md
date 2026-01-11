# Library Management System (Production Ready)

A professional, secure, and robust Library Management System built with Flask and Waitress. Designed for production stability and high performance on Windows.

## 🌟 Features

- **RBAC (Role-Based Access Control)**:
  - **Admin**: Full CRUD on books, users, and viewing all borrow history.
  - **User**: View books, borrow/return, and view personal history.
- **Production Infrastructure**:
  - **Waitress WSGI**: High-concurrency server for Windows.
  - **Environment Configuration**: Secure separation of dev/prod settings.
  - **Structured Logging**: Automatic log rotation and audit trails.
- **Security Hardening**:
  - **CSRF Protection**: Mitigates Cross-Site Request Forgery.
  - **Rate Limiting**: Protects against login brute-force.
  - **Secure Session Headers**: HTTPOnly, SameSite, and Secure flags enabled.
  - **SQL Injection Prevention**: Using SQLAlchemy ORM.

## 🛠 Installation

1. **Clone the repository**:
   ```powershell
   git clone <your-repo-url>
   cd MyUI
   ```

2. **Create Virtual Environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Environment Setup**:
   - Copy `.env.example` to `.env`
   - Generate a `SECRET_KEY`: `python -c "import secrets; print(secrets.token_hex(32))"`
   - Update `.env` with your unique key.

5. **Initialize Database & Start Server**:
   ```powershell
   python serve.py
   ```

## 🔐 Production Best Practices

- **Never share your `.env` file**: It contains your database credentials and secret keys.
- **Regular Backups**: Ensure the `instance/library.db` is backed up daily.
- **Logging**: Monitor `logs/library.log` for any unusual activity or errors.

## 🌐 Remote Access (ngrok)

To expose your library system securely for internet access:
1. Ensure the server is running (`python serve.py`).
2. Run ngrok: `ngrok http 8000`.
3. Use the provided HTTPS link for global access.

---
Built by Antigravity AI for High-Performance Library Management.
