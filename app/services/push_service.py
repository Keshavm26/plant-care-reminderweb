import json
import logging
from datetime import datetime
from flask import current_app
from pywebpush import webpush, WebPushException
from app.extensions import db
from app.models import PushSubscription, NotificationDeliveryLog, User

logger = logging.getLogger(__name__)

def ensure_vapid_keys():
    """
    Ensures VAPID keys are available. If not configured, generates an ephemeral or saved pair.
    """
    pub = current_app.config.get('VAPID_PUBLIC_KEY')
    priv = current_app.config.get('VAPID_PRIVATE_KEY')
    
    if not pub or not priv:
        try:
            from pywebpush import VAPID
            vapid = VAPID()
            vapid.generate_keys()
            pub = vapid.public_key
            priv = vapid.private_key
            current_app.config['VAPID_PUBLIC_KEY'] = pub
            current_app.config['VAPID_PRIVATE_KEY'] = priv
            logger.info("Generated automatic VAPID keys for session.")
        except Exception as e:
            logger.warning(f"Could not auto-generate VAPID keys: {e}")
            
    return pub, priv

def get_vapid_public_key():
    pub, _ = ensure_vapid_keys()
    return pub

def save_or_update_subscription(user_id, subscription_data, user_agent=''):
    """
    Saves or reactivates a push subscription from the client browser.
    subscription_data is the dict from PushSubscription.toJSON()
    """
    endpoint = subscription_data.get('endpoint')
    keys = subscription_data.get('keys', {})
    p256dh = keys.get('p256dh')
    auth = keys.get('auth')
    
    if not endpoint or not p256dh or not auth:
        return None, "Invalid subscription payload."
        
    sub = PushSubscription.query.filter_by(endpoint=endpoint).first()
    if sub:
        sub.user_id = user_id
        sub.p256dh = p256dh
        sub.auth = auth
        sub.is_active = True
        sub.last_used_at = datetime.utcnow()
    else:
        # Determine friendly device name
        device_name = "Desktop Browser"
        ua_lower = (user_agent or '').lower()
        if 'mobile' in ua_lower or 'android' in ua_lower or 'iphone' in ua_lower:
            device_name = "Mobile Device"
        elif 'macintosh' in ua_lower or 'mac os' in ua_lower:
            device_name = "Mac Desktop"
            
        sub = PushSubscription(
            user_id=user_id,
            endpoint=endpoint,
            p256dh=p256dh,
            auth=auth,
            device_name=device_name,
            user_agent=user_agent[:250] if user_agent else '',
            is_active=True,
            created_at=datetime.utcnow(),
            last_used_at=datetime.utcnow()
        )
        db.session.add(sub)
        
    db.session.commit()
    return sub, "Subscription saved successfully."

def send_web_push(subscription, payload_data, notification_id=None):
    """
    Sends a web push payload to a single subscription.
    Handles expired 404/410 subscriptions.
    """
    pub_key, priv_key = ensure_vapid_keys()
    if not priv_key:
        logger.warning("VAPID private key not available. Push delivery skipped.")
        return False, "VAPID key not configured."
        
    subscription_info = {
        "endpoint": subscription.endpoint,
        "keys": {
            "p256dh": subscription.p256dh,
            "auth": subscription.auth
        }
    }
    
    claim_email = current_app.config.get('VAPID_CLAIM_EMAIL', 'mailto:admin@plantcare.local')
    vapid_claims = {
        "sub": claim_email
    }
    
    payload_json = json.dumps(payload_data)
    
    try:
        response = webpush(
            subscription_info=subscription_info,
            data=payload_json,
            vapid_private_key=priv_key,
            vapid_claims=vapid_claims,
            ttl=86400 # 24 hours
        )
        status_code = getattr(response, 'status_code', 200)
        
        # Log success
        log = NotificationDeliveryLog(
            notification_id=notification_id,
            subscription_id=subscription.id,
            status='success',
            status_code=status_code,
            attempted_at=datetime.utcnow()
        )
        db.session.add(log)
        subscription.last_used_at = datetime.utcnow()
        db.session.commit()
        return True, "Push sent successfully."
        
    except WebPushException as ex:
        status_code = None
        if ex.response is not None:
            status_code = ex.response.status_code
            if status_code in (404, 410):
                # Subscription expired or unsubscribed
                subscription.is_active = False
                logger.info(f"Marking expired subscription {subscription.id} inactive.")
                
        err_msg = str(ex)
        log = NotificationDeliveryLog(
            notification_id=notification_id,
            subscription_id=subscription.id,
            status='failed',
            status_code=status_code,
            error_message=err_msg[:500],
            attempted_at=datetime.utcnow()
        )
        db.session.add(log)
        db.session.commit()
        logger.warning(f"WebPush failed for sub {subscription.id}: {err_msg}")
        return False, err_msg
    except Exception as e:
        err_msg = str(e)
        log = NotificationDeliveryLog(
            notification_id=notification_id,
            subscription_id=subscription.id,
            status='failed',
            error_message=err_msg[:500],
            attempted_at=datetime.utcnow()
        )
        db.session.add(log)
        db.session.commit()
        logger.error(f"Unexpected WebPush error for sub {subscription.id}: {err_msg}")
        return False, err_msg

def send_push_to_user(user_id, title, body, icon='/static/images/icons/icon-192.png', url='/dashboard', notification_id=None):
    """
    Sends push notification to all active devices of a user.
    """
    user = User.query.get(user_id)
    if not user:
        return 0
        
    # Check user preferences
    pref = user.get_or_create_preferences()
    # Note: caller checks specific watering/fertilizer toggles
    
    subscriptions = PushSubscription.query.filter_by(user_id=user_id, is_active=True).all()
    if not subscriptions:
        return 0
        
    payload = {
        "title": title,
        "body": body,
        "icon": icon,
        "badge": "/static/images/icons/icon-72.png",
        "url": url,
        "data": {
            "url": url,
            "sound": pref.sound_choice if pref.sound_enabled else None
        }
    }
    
    success_count = 0
    for sub in subscriptions:
        success, _ = send_web_push(sub, payload, notification_id)
        if success:
            success_count += 1
            
    return success_count
