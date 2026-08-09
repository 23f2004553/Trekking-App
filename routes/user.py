from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from datetime import datetime
from models import db, User, Trek, Booking

user_bp = Blueprint('user', __name__, url_prefix='/user')

def trekker_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'trekker':
            flash('Access denied. Trekker account required.', 'danger')
            return redirect(url_for('auth.login'))
        if current_user.status == 'blacklisted':
            flash('Your account is blacklisted.', 'danger')
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@user_bp.route('/dashboard')
@login_required
@trekker_required
def dashboard():
    open_treks = Trek.query.filter_by(status='Open').all()
    user_bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/dashboard.html', open_treks=open_treks, user_bookings=user_bookings)

@user_bp.route('/search')
@login_required
@trekker_required
def search():
    query = request.args.get('q', '').strip()
    difficulty = request.args.get('difficulty', '').strip()
    location = request.args.get('location', '').strip()

    treks_query = Trek.query.filter_by(status='Open')

    if query:
        treks_query = treks_query.filter(Trek.name.ilike(f'%{query}%'))
    if difficulty:
        treks_query = treks_query.filter_by(difficulty=difficulty)
    if location:
        treks_query = treks_query.filter(Trek.location.ilike(f'%{location}%'))

    treks_list = treks_query.all()
    locations = [loc[0] for loc in db.session.query(Trek.location).distinct().all()]

    return render_template('user/search.html', treks=treks_list, query=query, selected_diff=difficulty, selected_loc=location, locations=locations)

@user_bp.route('/trek/<int:trek_id>')
@login_required
@trekker_required
def trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    existing_booking = Booking.query.filter_by(user_id=current_user.id, trek_id=trek.id, status='Booked').first()
    return render_template('user/trek_detail.html', trek=trek, existing_booking=existing_booking)

@user_bp.route('/book/<int:trek_id>', methods=['POST'])
@login_required
@trekker_required
def book_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)

    if trek.status != 'Open':
        flash('This trek is currently not open for booking.', 'danger')
        return redirect(url_for('user.trek_detail', trek_id=trek.id))

    if trek.available_slots <= 0:
        flash('Sorry, this trek is fully booked.', 'danger')
        return redirect(url_for('user.trek_detail', trek_id=trek.id))

    existing_booking = Booking.query.filter_by(user_id=current_user.id, trek_id=trek.id, status='Booked').first()
    if existing_booking:
        flash('You have already booked this trek.', 'warning')
        return redirect(url_for('user.trek_detail', trek_id=trek.id))

    new_booking = Booking(
        user_id=current_user.id,
        trek_id=trek.id,
        booking_date=datetime.utcnow(),
        status='Booked',
        payment_status='Paid'
    )
    trek.available_slots -= 1

    db.session.add(new_booking)
    db.session.commit()

    flash('Trek booked successfully!', 'success')
    return redirect(url_for('user.my_bookings'))

@user_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
@trekker_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('user.my_bookings'))

    if booking.status == 'Booked':
        booking.status = 'Cancelled'
        if booking.trek:
            booking.trek.available_slots += 1
        db.session.commit()
        flash('Booking cancelled successfully.', 'info')

    return redirect(url_for('user.my_bookings'))

@user_bp.route('/history')
@login_required
@trekker_required
def my_bookings():
    bookings_list = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/my_bookings.html', bookings=bookings_list)

@user_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@trekker_required
def profile():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if email:
            existing = User.query.filter(User.email == email, User.id != current_user.id).first()
            if existing:
                flash('Email already in use by another account.', 'danger')
                return redirect(url_for('user.profile'))
            current_user.email = email

        if password:
            current_user.password_hash = generate_password_hash(password)

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('user.profile'))

    return render_template('user/profile.html')
