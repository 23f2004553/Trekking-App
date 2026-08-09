from flask import Blueprint, jsonify, request
from models import db, Trek, User, Booking, StaffProfile

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/treks', methods=['GET', 'POST'])
def api_treks():
    if request.method == 'POST':
        data = request.get_json() or {}
        new_trek = Trek(
            name=data.get('name'),
            location=data.get('location'),
            difficulty=data.get('difficulty', 'Easy'),
            duration=data.get('duration', 1),
            total_slots=data.get('total_slots', 10),
            available_slots=data.get('total_slots', 10),
            status=data.get('status', 'Open')
        )
        db.session.add(new_trek)
        db.session.commit()
        return jsonify({'id': new_trek.id, 'message': 'Trek created successfully'}), 201

    treks = Trek.query.all()
    result = []
    for t in treks:
        result.append({
            'id': t.id,
            'name': t.name,
            'location': t.location,
            'difficulty': t.difficulty,
            'duration': t.duration,
            'total_slots': t.total_slots,
            'available_slots': t.available_slots,
            'status': t.status,
            'assigned_staff_id': t.assigned_staff_id
        })
    return jsonify(result)

@api_bp.route('/treks/<int:trek_id>', methods=['GET', 'PUT', 'DELETE'])
def api_trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if request.method == 'DELETE':
        db.session.delete(trek)
        db.session.commit()
        return jsonify({'message': 'Trek deleted successfully'})

    if request.method == 'PUT':
        data = request.get_json() or {}
        trek.name = data.get('name', trek.name)
        trek.location = data.get('location', trek.location)
        trek.difficulty = data.get('difficulty', trek.difficulty)
        trek.status = data.get('status', trek.status)
        db.session.commit()
        return jsonify({'message': 'Trek updated successfully'})

    return jsonify({
        'id': trek.id,
        'name': trek.name,
        'location': trek.location,
        'difficulty': trek.difficulty,
        'duration': trek.duration,
        'total_slots': trek.total_slots,
        'available_slots': trek.available_slots,
        'status': trek.status
    })

@api_bp.route('/bookings', methods=['GET'])
def api_bookings():
    bookings = Booking.query.all()
    result = []
    for b in bookings:
        result.append({
            'id': b.id,
            'user_id': b.user_id,
            'user_name': b.user.username if b.user else None,
            'trek_id': b.trek_id,
            'trek_name': b.trek.name if b.trek else None,
            'booking_date': b.booking_date.isoformat(),
            'status': b.status,
            'payment_status': b.payment_status
        })
    return jsonify(result)

@api_bp.route('/users', methods=['GET'])
def api_users():
    users = User.query.all()
    result = []
    for u in users:
        result.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'role': u.role,
            'status': u.status
        })
    return jsonify(result)

@api_bp.route('/stats', methods=['GET'])
def api_stats():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role='trekker').count()
    total_staff = User.query.filter_by(role='staff').count()
    total_bookings = Booking.query.count()

    difficulty_counts = {
        'Easy': Trek.query.filter_by(difficulty='Easy').count(),
        'Moderate': Trek.query.filter_by(difficulty='Moderate').count(),
        'Hard': Trek.query.filter_by(difficulty='Hard').count()
    }

    return jsonify({
        'total_treks': total_treks,
        'total_users': total_users,
        'total_staff': total_staff,
        'total_bookings': total_bookings,
        'difficulty_counts': difficulty_counts
    })
