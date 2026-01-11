from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.models import db, Student
from app.auth.decorators import admin_required
from datetime import datetime
import re

students_bp = Blueprint('students', __name__, url_prefix='/students')

def is_valid_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_valid_phone(phone):
    """Validate phone format (international format)"""
    pattern = r'^(0|\+84)[0-9]{9,10}$'
    return re.match(pattern, phone.replace(' ', '').replace('-', '')) is not None

@students_bp.route('/')
@login_required
@admin_required
def list_students():
    """List all students with pagination and search"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    
    query = Student.query
    
    # Search filter
    if search:
        search_filter = f'%{search}%'
        query = query.filter(
            (Student.full_name.ilike(search_filter)) |
            (Student.student_id.ilike(search_filter))
        )
    
    # Pagination
    pagination = query.order_by(Student.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False
    )
    
    students = pagination.items
    
    return render_template('students/list.html', 
                         students=students, 
                         pagination=pagination,
                         search=search)

@students_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_student():
    """Add new student"""
    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        full_name = request.form.get('full_name', '').strip()
        date_of_birth = request.form.get('date_of_birth', '').strip()
        class_name = request.form.get('class_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validation
        errors = []
        
        if not student_id:
            errors.append('Student ID is required.')
        elif Student.query.filter_by(student_id=student_id).first():
            errors.append('Student ID already exists.')
        
        if not full_name:
            errors.append('Full name is required.')
        
        if not date_of_birth:
            errors.append('Date of birth is required.')
        else:
            try:
                dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
                # Check if date is reasonable
                if dob > datetime.now().date():
                    errors.append('Invalid date of birth.')
            except ValueError:
                errors.append('Invalid date format.')
        
        if not class_name:
            errors.append('Class/Department is required.')
        
        if not email or not is_valid_email(email):
            errors.append('Invalid email address.')
        
        if not phone or not is_valid_phone(phone):
            errors.append('Invalid phone number.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('students/form.html', student=None)
        
        # Create student
        student = Student(
            student_id=student_id,
            full_name=full_name,
            date_of_birth=datetime.strptime(date_of_birth, '%Y-%m-%d').date(),
            class_name=class_name,
            email=email,
            phone=phone,
            created_by=current_user.id
        )
        
        db.session.add(student)
        db.session.commit()
        
        flash(f'Student {full_name} added successfully!', 'success')
        return redirect(url_for('students.list_students'))
    
    return render_template('students/form.html', student=None)

@students_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_student(id):
    """Edit student information"""
    student = Student.query.get_or_404(id)
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        date_of_birth = request.form.get('date_of_birth', '').strip()
        class_name = request.form.get('class_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validation
        errors = []
        
        if not full_name:
            errors.append('Full name is required.')
        
        if not date_of_birth:
            errors.append('Date of birth is required.')
        else:
            try:
                dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
                if dob > datetime.now().date():
                    errors.append('Invalid date of birth.')
            except ValueError:
                errors.append('Invalid date format.')
        
        if not class_name:
            errors.append('Class/Department is required.')
        
        if not email or not is_valid_email(email):
            errors.append('Invalid email address.')
        
        if not phone or not is_valid_phone(phone):
            errors.append('Invalid phone number.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('students/form.html', student=student)
        
        # Update student
        student.full_name = full_name
        student.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        student.class_name = class_name
        student.email = email
        student.phone = phone
        student.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash(f'Student {full_name} updated successfully!', 'success')
        return redirect(url_for('students.list_students'))
    
    return render_template('students/form.html', student=student)

@students_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_student(id):
    """Delete student (admin only)"""
    
    student = Student.query.get_or_404(id)
    student_name = student.full_name
    
    db.session.delete(student)
    db.session.commit()
    
    flash(f'Student {student_name} deleted successfully!', 'success')
    return redirect(url_for('students.list_students'))
