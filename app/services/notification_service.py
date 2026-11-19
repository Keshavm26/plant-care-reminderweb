from datetime import datetime, date
from app.extensions import db
from app.models import Notification, User

def create_notification(user_id, title, message, notification_type='watering_due', plant_id=None, link_url='/dashboard'):
    """
    Creates an in-app notification if a duplicate hasn't already been created today.
    Returns the created Notification object or None if deduplicated.
    """
    now = datetime.now()
    start_of_day = datetime.combine(now.date(), datetime.min.time())
    
    # Check for existing notification with same type & plant created today
    existing = Notification.query.filter(
        Notification.user_id == user_id,
        Notification.plant_id == plant_id,
        Notification.notification_type == notification_type,
        Notification.created_at >= start_of_day
    ).first()
    
    if existing:
        return existing
        
    notif = Notification(
        user_id=user_id,
        plant_id=plant_id,
        title=title,
        message=message,
        notification_type=notification_type,
        is_read=False,
        link_url=link_url,
        created_at=now
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def mark_notification_read(notification_id, user_id):
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if notif:
        notif.is_read = True
        db.session.commit()
        return True
    return False

def mark_all_notifications_read(user_id):
    Notification.query.filter_by(user_id=user_id, is_read=False).update({'is_read': True})
    db.session.commit()

def delete_notification(notification_id, user_id):
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if notif:
        db.session.delete(notif)
        db.session.commit()
        return True
    return False

def get_unread_count(user_id):
    return Notification.query.filter_by(user_id=user_id, is_read=False).count()
