from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services.dynamodb_service import get_transport, get_hotel, create_booking, get_user_bookings, cancel_booking
from app.services.sns_service import publish_booking_confirmation, publish_cancellation_alert
from functools import wraps

booking_bp = Blueprint('booking', __name__, url_prefix='/booking')

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@booking_bp.route('/review/<entity_type>/<entity_id>', methods=['GET'])
@login_required
def review_booking(entity_type, entity_id):
    # entity_type = 'transport' or 'hotel'
    entity = None
    if entity_type == 'transport':
        entity = get_transport(entity_id)
        if not entity:
            flash('Transport not found.', 'danger')
            return redirect(url_for('search.home'))
    elif entity_type == 'hotel':
        entity = get_hotel(entity_id)
        if not entity:
            flash('Hotel not found.', 'danger')
            return redirect(url_for('search.home'))

    return render_template('booking/review.html', entity=entity, entity_type=entity_type)

@booking_bp.route('/confirm', methods=['POST'])
@login_required
def confirm_booking():
    entity_id = request.form.get('entity_id')
    entity_type = request.form.get('entity_type')
    amount = request.form.get('amount')
    
    # In a real app, verify amount mathematically from DB and decrement available capacity
    # For simulation, we assume success
    
    booking_id = create_booking(session['user_id'], entity_id, entity_type, amount)
    
    # Trigger SNS Notification
    publish_booking_confirmation(session['user_email'], f"{entity_type.capitalize()} Booking ID: {booking_id}")
    
    flash('Booking confirmed successfully! A confirmation notification has been sent.', 'success')
    return redirect(url_for('booking.dashboard'))

@booking_bp.route('/dashboard')
@login_required
def dashboard():
    bookings = get_user_bookings(session['user_id'])
    return render_template('booking/dashboard.html', bookings=bookings)

@booking_bp.route('/cancel/<booking_id>', methods=['POST'])
@login_required
def cancel(booking_id):
    # In a real app, check if booking belongs to user
    cancel_booking(booking_id)
    
    # Trigger SNS Notification
    publish_cancellation_alert(session['user_email'], booking_id)
    
    flash('Booking cancelled successfully.', 'success')
    return redirect(url_for('booking.dashboard'))
