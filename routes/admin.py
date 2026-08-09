from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from models import db, User, StaffProfile, Trek, Booking

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role='trekker').count()
    total_staff = User.query.filter_by(role='staff').count()
    total_bookings = Booking.query.count()
    
    pending_staff = StaffProfile.query.filter_by(status='pending').all()
    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(5).all()
    
    return render_template(
        'admin/dashboard.html',
        total_treks=total_treks,
        total_users=total_users,
        total_staff=total_staff,
        total_bookings=total_bookings,
        pending_staff=pending_staff,
        recent_bookings=recent_bookings
    )

@admin_bp.route('/treks')
@login_required
@admin_required
def treks():
    query = request.args.get('q', '').strip()
    if query:
        if query.isdigit():
            treks_list = Trek.query.filter((Trek.id == int(query)) | (Trek.name.ilike(f'%{query}%'))).all()
        else:
            treks_list = Trek.query.filter(Trek.name.ilike(f'%{query}%')).all()
    else:
        treks_list = Trek.query.all()
    return render_template('admin/treks.html', treks=treks_list, query=query)

@admin_bp.route('/trek/new', methods=['GET', 'POST'])
@login_required
@admin_required
def create_trek():
    staff_members = StaffProfile.query.filter_by(status='approved').all()
    if request.method == 'POST':
        name = request.form.get('name')
        location = request.form.get('location')
        difficulty = request.form.get('difficulty')
        duration = int(request.form.get('duration', 1))
        total_slots = int(request.form.get('total_slots', 10))
        assigned_staff_id = request.form.get('assigned_staff_id')
        status = request.form.get('status', 'Open')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None
        staff_id = int(assigned_staff_id) if assigned_staff_id and assigned_staff_id.isdigit() else None

        new_trek = Trek(
            name=name,
            location=location,
            difficulty=difficulty,
            duration=duration,
            total_slots=total_slots,
            available_slots=total_slots,
            assigned_staff_id=staff_id,
            status=status,
            start_date=start_date,
            end_date=end_date
        )
        db.session.add(new_trek)
        db.session.commit()
        flash('Trek created successfully!', 'success')
        return redirect(url_for('admin.treks'))

    return render_template('admin/trek_form.html', staff_members=staff_members, trek=None)

@admin_bp.route('/trek/<int:trek_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    staff_members = StaffProfile.query.filter_by(status='approved').all()
    if request.method == 'POST':
        trek.name = request.form.get('name')
        trek.location = request.form.get('location')
        trek.difficulty = request.form.get('difficulty')
        trek.duration = int(request.form.get('duration', 1))
        new_total_slots = int(request.form.get('total_slots', 10))
        
        diff_slots = new_total_slots - trek.total_slots
        trek.total_slots = new_total_slots
        trek.available_slots = max(0, trek.available_slots + diff_slots)

        assigned_staff_id = request.form.get('assigned_staff_id')
        trek.assigned_staff_id = int(assigned_staff_id) if assigned_staff_id and assigned_staff_id.isdigit() else None
        trek.status = request.form.get('status', trek.status)
        
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        trek.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
        trek.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None

        db.session.commit()
        flash('Trek updated successfully!', 'success')
        return redirect(url_for('admin.treks'))

    return render_template('admin/trek_form.html', staff_members=staff_members, trek=trek)

@admin_bp.route('/trek/<int:trek_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash('Trek deleted successfully.', 'info')
    return redirect(url_for('admin.treks'))

@admin_bp.route('/staff')
@login_required
@admin_required
def staff():
    query = request.args.get('q', '').strip()
    if query:
        if query.isdigit():
            staff_list = StaffProfile.query.filter((StaffProfile.id == int(query)) | (StaffProfile.name.ilike(f'%{query}%'))).all()
        else:
            staff_list = StaffProfile.query.filter(StaffProfile.name.ilike(f'%{query}%')).all()
    else:
        staff_list = StaffProfile.query.all()
    return render_template('admin/staff.html', staff_list=staff_list, query=query)

@admin_bp.route('/staff/<int:staff_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_staff(staff_id):
    staff_profile = StaffProfile.query.get_or_404(staff_id)
    staff_profile.status = 'approved'
    if staff_profile.user:
        staff_profile.user.status = 'active'
    db.session.commit()
    flash(f'Staff member {staff_profile.name} approved successfully!', 'success')
    return redirect(url_for('admin.staff'))

@admin_bp.route('/staff/<int:staff_id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_staff(staff_id):
    staff_profile = StaffProfile.query.get_or_404(staff_id)
    staff_profile.status = 'blacklisted'
    if staff_profile.user:
        staff_profile.user.status = 'blacklisted'
    db.session.commit()
    flash(f'Staff member {staff_profile.name} has been blacklisted.', 'warning')
    return redirect(url_for('admin.staff'))

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    query = request.args.get('q', '').strip()
    if query:
        if query.isdigit():
            users_list = User.query.filter(User.role == 'trekker').filter((User.id == int(query)) | (User.username.ilike(f'%{query}%'))).all()
        else:
            users_list = User.query.filter(User.role == 'trekker').filter(User.username.ilike(f'%{query}%')).all()
    else:
        users_list = User.query.filter_by(role='trekker').all()
    return render_template('admin/users.html', users_list=users_list, query=query)

@admin_bp.route('/user/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot change admin status.', 'danger')
        return redirect(url_for('admin.users'))
    
    if user.status == 'active':
        user.status = 'blacklisted'
        flash(f'User {user.username} blacklisted.', 'warning')
    else:
        user.status = 'active'
        flash(f'User {user.username} activated.', 'success')
        
    db.session.commit()
    return redirect(url_for('admin.users'))

@admin_bp.route('/bookings')
@login_required
@admin_required
def bookings():
    bookings_list = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=bookings_list)
