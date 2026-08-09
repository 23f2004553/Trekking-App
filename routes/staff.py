from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, StaffProfile, Trek, Booking

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')

def staff_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'staff':
            flash('Access denied. Staff privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        if current_user.status != 'active':
            flash('Your account is not active or approved.', 'warning')
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@staff_bp.route('/dashboard')
@login_required
@staff_required
def dashboard():
    staff_profile = StaffProfile.query.filter_by(user_id=current_user.id).first()
    if not staff_profile:
        flash('Staff profile not found.', 'danger')
        return redirect(url_for('auth.login'))

    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_profile.id).all()
    trek_data = []
    for trek in assigned_treks:
        participant_count = Booking.query.filter_by(trek_id=trek.id, status='Booked').count()
        trek_data.append({
            'trek': trek,
            'participant_count': participant_count
        })

    return render_template('staff/dashboard.html', staff_profile=staff_profile, trek_data=trek_data)

@staff_bp.route('/trek/<int:trek_id>', methods=['GET', 'POST'])
@login_required
@staff_required
def trek_detail(trek_id):
    staff_profile = StaffProfile.query.filter_by(user_id=current_user.id).first()
    trek = Trek.query.get_or_404(trek_id)

    if trek.assigned_staff_id != staff_profile.id:
        flash('You are not authorized to manage this trek.', 'danger')
        return redirect(url_for('staff.dashboard'))

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_details':
            available_slots = request.form.get('available_slots')
            status = request.form.get('status')
            if available_slots and available_slots.isdigit():
                trek.available_slots = int(available_slots)
            if status in ['Pending', 'Approved', 'Open', 'Closed', 'Started', 'Completed']:
                trek.status = status
            db.session.commit()
            flash('Trek updated successfully!', 'success')
        elif action == 'mark_completed':
            trek.status = 'Completed'
            bookings = Booking.query.filter_by(trek_id=trek.id, status='Booked').all()
            for b in bookings:
                b.status = 'Completed'
            db.session.commit()
            flash('Trek marked as Completed and participants updated.', 'success')

        return redirect(url_for('staff.trek_detail', trek_id=trek.id))

    participants = Booking.query.filter_by(trek_id=trek.id).all()
    return render_template('staff/trek_detail.html', trek=trek, participants=participants)
