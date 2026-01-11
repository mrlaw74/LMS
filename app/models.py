from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    created_students = db.relationship('Student', backref='creator', lazy='dynamic')
    borrows = db.relationship('BorrowRecord', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """Hash and set user password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches the hash"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Returns True if user has administrative privileges"""
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'


class Student(db.Model):
    """Student record information"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(100), nullable=False, index=True)
    date_of_birth = db.Column(db.Date, nullable=False)
    class_name = db.Column(db.String(50), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    
    # Audit tracking
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Student {self.student_id} - {self.full_name}>'


class Book(db.Model):
    """Book model for inventory management"""
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    book_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    author = db.Column(db.String(100), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    total_copies = db.Column(db.Integer, default=1)
    available_copies = db.Column(db.Integer, default=1, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    borrows = db.relationship('BorrowRecord', backref='book', lazy='dynamic')
    
    def is_available(self):
        """Returns True if there are copies available for borrow"""
        return self.available_copies > 0
    
    def status(self):
        """Returns availability status as a string"""
        return "Available" if self.is_available() else "Full"
    
    def __repr__(self):
        return f'<Book {self.book_code} - {self.title}>'


class BorrowRecord(db.Model):
    """Records for book borrowings"""
    __tablename__ = 'borrow_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False, index=True)
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    due_date = db.Column(db.DateTime, nullable=False, index=True)
    returned_at = db.Column(db.DateTime, nullable=True, index=True)
    
    def get_status(self):
        """Returns BORROWED, RETURNED, or OVERDUE"""
        if self.returned_at:
            return "RETURNED"
        if datetime.utcnow() > self.due_date:
            return "OVERDUE"
        return "BORROWED"
    
    def status_class(self):
        """Returns Bootstrap badge class for status"""
        status = self.get_status()
        if status == "RETURNED":
            return "secondary"
        if status == "OVERDUE":
            return "danger"
        return "primary"

    def __repr__(self):
        return f'<BorrowRecord User:{self.user_id} Book:{self.book_id}>'
