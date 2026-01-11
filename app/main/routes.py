from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import Student, User
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Application entry point - redirects to dashboard if authenticated"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard view with system statistics"""
    # Calculate statistics
    total_students = Student.query.count()
    total_users = User.query.count()
    
    # Recent student registrations (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_students = Student.query.filter(
        Student.created_at >= week_ago
    ).order_by(Student.created_at.desc()).limit(5).all()
    
    # Records managed by the current user
    my_students_count = Student.query.filter_by(created_by=current_user.id).count()
    
    stats = {
        'total_students': total_students,
        'total_users': total_users,
        'my_students': my_students_count,
        'recent_students': recent_students
    }
    
    return render_template('main/dashboard.html', stats=stats)
