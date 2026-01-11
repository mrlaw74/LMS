from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, Book, BorrowRecord, User
from app.auth.decorators import admin_required
from datetime import datetime, timedelta
import logging

borrow_bp = Blueprint('borrow', __name__)

@borrow_bp.route('/borrow/<int:book_id>', methods=['POST'])
@login_required
def borrow_book(book_id):
    """Handle book borrow requests"""
    book = Book.query.get_or_404(book_id)
    
    # Business rules
    if not book.is_available():
        flash('This book is currently unavailable.', 'danger')
        return redirect(url_for('books.list_books'))
    
    # Check borrow limit (max 3 active borrows)
    active_borrows = BorrowRecord.query.filter_by(
        user_id=current_user.id, 
        returned_at=None
    ).count()
    
    if active_borrows >= 3:
        flash('You have reached the maximum limit of 3 borrowed books.', 'warning')
        return redirect(url_for('books.list_books'))
    
    # Transactional update
    try:
        book.available_copies -= 1
        
        # Default due date: 14 days from now
        due_date = datetime.utcnow() + timedelta(days=14)
        
        record = BorrowRecord(
            user_id=current_user.id,
            book_id=book.id,
            due_date=due_date
        )
        
        db.session.add(record)
        db.session.commit()
        logging.info(f"Book Borrowed: Book ID {book.id} by User ID {current_user.id}")
        flash(f'Successfully borrowed "{book.title}". Due date: {due_date.strftime("%m/%d/%Y")}', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred during the transaction.', 'danger')
        
    return redirect(url_for('books.list_books'))

@borrow_bp.route('/return/<int:borrow_id>', methods=['POST'])
@login_required
def return_book(borrow_id):
    """Handle book return requests"""
    record = BorrowRecord.query.get_or_404(borrow_id)
    
    # Access control: Only borrower or admin can return
    if record.user_id != current_user.id and not current_user.is_admin():
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('borrow.my_borrows'))
        
    if record.returned_at:
        flash('Book has already been returned.', 'info')
        return redirect(url_for('borrow.my_borrows'))
    
    try:
        record.returned_at = datetime.utcnow()
        record.book.available_copies += 1
        db.session.commit()
        logging.info(f"Book Returned: Record ID {record.id} by User ID {current_user.id}")
        flash(f'Returned "{record.book.title}" successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred during the return process.', 'danger')
        
    if current_user.is_admin():
        return redirect(url_for('borrow.all_records'))
    return redirect(url_for('borrow.my_borrows'))

@borrow_bp.route('/my-borrows')
@login_required
def my_borrows():
    """View personal borrow history"""
    records = BorrowRecord.query.filter_by(user_id=current_user.id).order_by(BorrowRecord.borrowed_at.desc()).all()
    return render_template('borrow/my_borrows.html', records=records)

@borrow_bp.route('/borrow-records')
@login_required
@admin_required
def all_records():
    """View all borrow records (Admin only)"""
        
    records = BorrowRecord.query.order_by(BorrowRecord.borrowed_at.desc()).all()
    return render_template('borrow/borrow_records.html', records=records)
