import logging
from datetime import datetime, date
from app.extensions import db, scheduler
from app.models import Plant, WateringSchedule, FertilizerSchedule, User, UserPreference
from app.services.notification_service import create_notification
from app.services.push_service import send_push_to_user

logger = logging.getLogger(__name__)

def check_and_dispatch_reminders(app):
    """
    Background job function executed by APScheduler.
    Finds due watering and fertilizer schedules, creates in-app notifications,
    and dispatches Web Push notifications to connected devices.
    """
    with app.app_context():
        now = datetime.utcnow()
        today = date.today()
        logger.debug(f"[Scheduler] Running reminder check at {now.isoformat()}")
        
        # 1. Process Watering Schedules
        active_watering = WateringSchedule.query.filter_by(is_active=True).all()
        for sched in active_watering:
            target = sched.snooze_until or sched.next_watered_date
            if not target:
                continue
                
            if target.date() <= today:
                plant = sched.plant
                if not plant:
                    continue
                user = plant.owner
                pref = user.get_or_create_preferences()
                
                is_overdue = target.date() < today
                
                # Check preferences
                if is_overdue and not pref.overdue_push_enabled and not pref.in_app_enabled:
                    continue
                if not is_overdue and not pref.watering_push_enabled and not pref.in_app_enabled:
                    continue
                    
                title = f"PlantCare – Watering Reminder"
                if is_overdue:
                    days_over = (today - target.date()).days
                    body = f"Your {plant.name} is {days_over} day(s) overdue for watering! Please check its soil."
                    notif_type = 'overdue'
                else:
                    body = f"Your {plant.name} needs water today! Time to check its soil and give it some care."
                    notif_type = 'watering_due'
                    
                notif = None
                if pref.in_app_enabled:
                    notif = create_notification(
                        user_id=user.id,
                        title=title,
                        message=body,
                        notification_type=notif_type,
                        plant_id=plant.id,
                        link_url=f"/watering"
                    )
                    
                if pref.watering_push_enabled or (is_overdue and pref.overdue_push_enabled):
                    notif_id = notif.id if notif else None
                    send_push_to_user(
                        user_id=user.id,
                        title=title,
                        body=body,
                        url="/watering",
                        notification_id=notif_id
                    )

        # 2. Process Fertilizer Schedules
        active_fertilizer = FertilizerSchedule.query.filter_by(is_active=True).all()
        for sched in active_fertilizer:
            target = sched.snooze_until or sched.next_fertilized_date
            if not target:
                continue
                
            if target.date() <= today:
                plant = sched.plant
                if not plant:
                    continue
                user = plant.owner
                pref = user.get_or_create_preferences()
                
                is_overdue = target.date() < today
                
                if is_overdue and not pref.overdue_push_enabled and not pref.in_app_enabled:
                    continue
                if not is_overdue and not pref.fertilizer_push_enabled and not pref.in_app_enabled:
                    continue
                    
                title = "PlantCare – Fertilizer Reminder"
                if is_overdue:
                    days_over = (today - target.date()).days
                    body = f"Fertilizing for {plant.name} is {days_over} day(s) overdue ({sched.fertilizer_type})."
                    notif_type = 'overdue'
                else:
                    body = f"Your {plant.name} fertilizer schedule is due today ({sched.fertilizer_type})."
                    notif_type = 'fertilizer_due'
                    
                notif = None
                if pref.in_app_enabled:
                    notif = create_notification(
                        user_id=user.id,
                        title=title,
                        message=body,
                        notification_type=notif_type,
                        plant_id=plant.id,
                        link_url=f"/fertilizer"
                    )
                    
                if pref.fertilizer_push_enabled or (is_overdue and pref.overdue_push_enabled):
                    notif_id = notif.id if notif else None
                    send_push_to_user(
                        user_id=user.id,
                        title=title,
                        body=body,
                        url="/fertilizer",
                        notification_id=notif_id
                    )

def init_scheduler(app):
    """
    Initializes and starts the APScheduler background worker.
    """
    if not scheduler.running:
        interval_secs = app.config.get('SCHEDULER_INTERVAL_SECONDS', 60)
        scheduler.add_job(
            id='check_plantcare_reminders',
            func=check_and_dispatch_reminders,
            args=[app],
            trigger='interval',
            seconds=interval_secs,
            replace_existing=True
        )
        scheduler.start()
        logger.info(f"APScheduler started with interval {interval_secs}s.")
