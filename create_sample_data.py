"""
Sampling Script
Populate database with initial test data
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app import create_app, db
from app.models import User, Student, Book, BorrowRecord
from datetime import datetime, timedelta
import random

# Use environment configuration
env_config = os.environ.get('FLASK_ENV', 'development')
app = create_app(env_config)

def populate_test_data():
    with app.app_context():
        # Ensure tables exist
        db.create_all()
        
        # Prevent duplicate data creation
        if User.query.count() > 0:
            print("System already contains data. Populate script aborted.")
            return
        
        print("Initializing test data...")
        
        # 1. Initialize users
        admin = User(username='admin', email='admin@library.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        
        student_user = User(username='student', email='student@library.com', role='user')
        student_user.set_password('student123')
        db.session.add(student_user)
        
        db.session.commit()
        print("Created administrative and student accounts.")
        
        # 2. Generate student records
        first_names = ['James', 'Mary', 'Robert', 'Patricia', 'John', 'Jennifer', 'Michael', 'Linda']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
        departments = ['Computer Science', 'Electronic Engineering', 'Mechanical Engineering', 'Economics', 'Business Administration']
        
        for i in range(1, 11):
            full_name = f"{random.choice(first_names)} {random.choice(last_names)}"
            student_id = f"STU{datetime.now().year}{str(i).zfill(4)}"
            birth_delta = random.randint(18*365, 25*365)
            dob = datetime.now().date() - timedelta(days=birth_delta)
            
            s = Student(
                student_id=student_id,
                full_name=full_name,
                date_of_birth=dob,
                class_name=random.choice(departments),
                email=f"{student_id.lower()}@university.edu",
                phone=f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
                created_by=admin.id
            )
            db.session.add(s)
        
        print(f"Generated student records.")
        
        # 3. Generate book records
        sample_books = [
            ("BK001", "Clean Code", "Robert C. Martin", "Technology", 10, 10),
            ("BK002", "Python Crash Course", "Eric Matthes", "Technology", 5, 5),
            ("BK003", "The Great Gatsby", "F. Scott Fitzgerald", "Literature", 3, 3),
            ("BK004", "Brief Answers to the Big Questions", "Stephen Hawking", "Science", 7, 7),
            ("BK005", "The Art of Computer Programming", "Donald Knuth", "Technology", 2, 2)
        ]
        
        book_objs = []
        for code, title, author, cat, total, avail in sample_books:
            b = Book(
                book_code=code,
                title=title,
                author=author,
                category=cat,
                total_copies=total,
                available_copies=avail
            )
            db.session.add(b)
            book_objs.append(b)
            
        db.session.commit()
        print(f"Generated {len(sample_books)} book records.")
        
        # 4. Create a sample borrow record (Overdue for student_user)
        # Borrow BK003 which has 3 copies
        overdue_book = book_objs[2] 
        record = BorrowRecord(
            user_id=student_user.id,
            book_id=overdue_book.id,
            borrowed_at=datetime.utcnow() - timedelta(days=20),
            due_date=datetime.utcnow() - timedelta(days=6)
        )
        db.session.add(record)
        overdue_book.available_copies -= 1
        
        db.session.commit()
        print("Created a sample overdue borrow record.")
        
        print("\n" + "="*50)
        print("Setup complete.")
        print("-" * 50)
        print("Credentials:")
        print("  Administrator: admin   / admin123")
        print("  Student User:  student / student123")
        print("="*50)

if __name__ == '__main__':
    populate_test_data()
