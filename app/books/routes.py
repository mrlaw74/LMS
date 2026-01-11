from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.models import db, Book
from app.auth.decorators import admin_required

books_bp = Blueprint('books', __name__, url_prefix='/books')

@books_bp.route('/')
@login_required
def list_books():
    """List all books with search and filter functionality"""
    search = request.args.get('search', '').strip()
    available_only = request.args.get('available_only') == 'on'
    
    query = Book.query
    
    if search:
        search_filter = f'%{search}%'
        query = query.filter(
            (Book.title.ilike(search_filter)) |
            (Book.author.ilike(search_filter)) |
            (Book.book_code.ilike(search_filter))
        )
    
    if available_only:
        query = query.filter(Book.available_copies > 0)
        
    books = query.order_by(Book.created_at.desc()).all()
    
    return render_template('books/list.html', books=books, search=search, available_only=available_only)

@books_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_book():
    """Add a new book record (Admin only)"""
        
    if request.method == 'POST':
        book_code = request.form.get('book_code', '').strip()
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        category = request.form.get('category', '').strip()
        total_copies = request.form.get('total_copies', type=int)
        available_copies = request.form.get('available_copies', type=int)
        
        # Validation
        errors = []
        if not book_code or Book.query.filter_by(book_code=book_code).first():
            errors.append('Invalid or duplicate Book Code.')
        if not title:
            errors.append('Title is required.')
        if total_copies is None or total_copies < 0:
            errors.append('Total copies must be a non-negative integer.')
        if available_copies is None or available_copies < 0:
            errors.append('Available copies must be a non-negative integer.')
        if available_copies > total_copies:
            errors.append('Available copies cannot exceed total copies.')
            
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('books/form.html', book=None)
            
        new_book = Book(
            book_code=book_code,
            title=title,
            author=author,
            category=category,
            total_copies=total_copies,
            available_copies=available_copies
        )
        db.session.add(new_book)
        db.session.commit()
        
        flash(f'Book "{title}" added successfuly.', 'success')
        return redirect(url_for('books.list_books'))
        
    return render_template('books/form.html', book=None)

@books_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_book(id):
    """Update book information (Admin only)"""
        
    book = Book.query.get_or_404(id)
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        category = request.form.get('category', '').strip()
        total_copies = request.form.get('total_copies', type=int)
        available_copies = request.form.get('available_copies', type=int)
        
        # Validation
        errors = []
        if not title:
            errors.append('Title is required.')
        if total_copies is None or total_copies < 0:
            errors.append('Total copies must be a non-negative integer.')
        if available_copies is None or available_copies < 0:
            errors.append('Available copies must be a non-negative integer.')
        if available_copies > total_copies:
            errors.append('Available copies cannot exceed total copies.')
            
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('books/form.html', book=book)
            
        book.title = title
        book.author = author
        book.category = category
        book.total_copies = total_copies
        book.available_copies = available_copies
        
        db.session.commit()
        flash(f'Book "{title}" updated successfuly.', 'success')
        return redirect(url_for('books.list_books'))
        
    return render_template('books/form.html', book=book)

@books_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_book(id):
    """Remove a book record (Admin only)"""
        
    book = Book.query.get_or_404(id)
    title = book.title
    db.session.delete(book)
    db.session.commit()
    
    flash(f'Book "{title}" deleted successfuly.', 'success')
    return redirect(url_for('books.list_books'))
