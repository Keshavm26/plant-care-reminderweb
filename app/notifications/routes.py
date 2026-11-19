from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Notification
from app.services.notification_service import mark_notification_read, mark_all_notifications_read, delete_notification, get_unread_count
from app.notifications import notifications_bp

@notifications_bp.route('/notifications')
@login_required
def index():
    user = current_user
    filter_type = request.args.get('type', 'all')
    
    query = Notification.query.filter_by(user_id=user.id)
    if filter_type != 'all':
        query = query.filter_by(notification_type=filter_type)
        
    notifications = query.order_by(Notification.created_at.desc()).all()
    unread_count = get_unread_count(user.id)
    
    return render_template('notifications/index.html',
                           notifications=notifications,
                           unread_count=unread_count,
                           selected_filter=filter_type)

@notifications_bp.route('/api/notifications/unread-count')
@login_required
def unread_count_api():
    count = get_unread_count(current_user.id)
    return jsonify({'unread_count': count})

@notifications_bp.route('/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_read(notification_id):
    mark_notification_read(notification_id, current_user.id)
    return redirect(request.referrer or url_for('notifications.index'))

@notifications_bp.route('/notifications/read-all', methods=['POST'])
@login_required
def read_all():
    mark_all_notifications_read(current_user.id)
    flash('All notifications marked as read.', 'info')
    return redirect(request.referrer or url_for('notifications.index'))

@notifications_bp.route('/notifications/<int:notification_id>/delete', methods=['POST'])
@login_required
def delete(notification_id):
    delete_notification(notification_id, current_user.id)
    flash('Notification dismissed.', 'info')
    return redirect(request.referrer or url_for('notifications.index'))
