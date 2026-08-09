from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, StaffProfile

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'staff':
            return redirect(url_for('staff.dashboard'))
        else:
            return redirect(url_for('user.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('auth.login'))
        
        if user.status == 'blacklisted':
            flash('Your account has been blacklisted. Please contact administrator.', 'danger')
            return redirect(url_for('auth.login'))
            
        if user.role == 'staff' and user.status == 'pending':
            flash('Your staff registration is pending admin approval.', 'warning')
            return redirect(url_for('auth.login'))
            
        login_user(user)
        flash('Logged in successfully!', 'success')
        
        if user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif user.role == 'staff':
            return redirect(url_for('staff.dashboard'))
        else:
            return redirect(url_for('user.dashboard'))
            
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        name = request.form.get('name')
        contact = request.form.get('contact')

        if role not in ['trekker', 'staff']:
            flash('Invalid role selected.', 'danger')
            return redirect(url_for('auth.register'))

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or email already exists.', 'danger')
            return redirect(url_for('auth.register'))

        password_hash = generate_password_hash(password)
        
        if role == 'staff':
            user = User(username=username, email=email, password_hash=password_hash, role='staff', status='pending')
            db.session.add(user)
            db.session.commit()
            
            staff_profile = StaffProfile(user_id=user.id, name=name if name else username, contact_details=contact, status='pending')
            db.session.add(staff_profile)
            db.session.commit()
            
            flash('Staff registration submitted! Awaiting Admin approval.', 'info')
        else:
            user = User(username=username, email=email, password_hash=password_hash, role='trekker', status='active')
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))
