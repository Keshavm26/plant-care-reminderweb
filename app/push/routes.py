from flask import request, jsonify, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models import PushSubscription, Plant, WateringSchedule, Notification
from app.services.push_service import get_vapid_public_key, save_or_update_subscription, send_push_to_user
from app.services.notification_service import create_notification
from app.push import push_bp

@push_bp.route('/api/push/public-key')
@login_required
def public_key():
    pub_key = get_vapid_public_key()
    return jsonify({'publicKey': pub_key})

@push_bp.route('/api/push/subscribe', methods=['POST'])
@login_required
def subscribe():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No subscription payload provided.'}), 400
        
    ua = request.headers.get('User-Agent', '')
    sub, msg = save_or_update_subscription(current_user.id, data, user_agent=ua)
    if sub:
        return jsonify({'success': True, 'message': msg})
    return jsonify({'success': False, 'error': msg}), 400

@push_bp.route('/api/push/unsubscribe', methods=['POST'])
@login_required
def unsubscribe():
    data = request.get_json() or {}
    endpoint = data.get('endpoint')
    if endpoint:
        sub = PushSubscription.query.filter_by(user_id=current_user.id, endpoint=endpoint).first()
        if sub:
            sub.is_active = False
            db.session.commit()
            return jsonify({'success': True, 'message': 'Device subscription removed.'})
    return jsonify({'success': False, 'error': 'Subscription not found.'}), 404

@push_bp.route('/api/push/test', methods=['POST'])
@login_required
def send_test_push():
    """
    Sends a test push notification to all active devices of current user.
    """
    user = current_user
    title = "PlantCare – Notification Test"
    body = "Great news! Your device is now connected to PlantCare reminders. You'll receive timely watering alerts even when the website is closed."
    
    # Also log in-app notification
    notif = create_notification(
        user_id=user.id,
        title=title,
        message=body,
        notification_type='system',
        link_url='/settings'
    )
    
    delivered = send_push_to_user(
        user_id=user.id,
        title=title,
        body=body,
        url="/settings",
        notification_id=notif.id if notif else None
    )
    
    if delivered > 0:
        return jsonify({
            'success': True,
            'message': f'Test notification sent to {delivered} connected device(s) successfully!'
        })
    else:
        # Check if user has active subscriptions
        count = PushSubscription.query.filter_by(user_id=user.id, is_active=True).count()
        if count == 0:
            return jsonify({
                'success': False,
                'error': 'No connected devices found. Please click "Enable Notifications" first to register this browser.'
            }), 400
        return jsonify({
            'success': False,
            'error': 'Notification delivery could not reach devices. Note: Web Push requires localhost or an active HTTPS origin.'
        }), 500

@push_bp.route('/api/push/simulate-due', methods=['POST'])
@login_required
def simulate_due():
    """
    Demo feature: Simulates a scheduled reminder becoming due immediately for the user's first plant.
    """
    plant = current_user.plants.first()
    if not plant:
        return jsonify({'success': False, 'error': 'Please add at least one plant before simulating a reminder.'}), 400
        
    title = "PlantCare – Watering Reminder (Simulated)"
    body = f"Your {plant.name} plant needs attention today! Time to check its soil and watering needs."
    
    notif = create_notification(
        user_id=current_user.id,
        title=title,
        message=body,
        notification_type='watering_due',
        plant_id=plant.id,
        link_url='/watering'
    )
    
    delivered = send_push_to_user(
        user_id=current_user.id,
        title=title,
        body=body,
        url="/watering",
        notification_id=notif.id if notif else None
    )
    
    return jsonify({
        'success': True,
        'message': f'Simulated watering reminder dispatched for "{plant.name}". In-app notification created; delivered to {delivered} web push device(s).'
    })
