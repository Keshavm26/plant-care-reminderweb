from datetime import datetime, date, timedelta
from app.extensions import db
from app.models import Plant, WateringSchedule, FertilizerSchedule, CareActivity, Notification
from app.services.notification_service import create_notification

def calculate_next_date(from_date, frequency_days):
    if isinstance(from_date, datetime):
        return from_date + timedelta(days=frequency_days)
    elif isinstance(from_date, date):
        return datetime.combine(from_date + timedelta(days=frequency_days), datetime.min.time())
    return datetime.utcnow() + timedelta(days=frequency_days)

def create_initial_schedules(plant):
    """
    Creates the recurring watering and fertilizer schedules for a newly registered plant.
    """
    now = datetime.utcnow()
    
    # Watering schedule
    w_freq = plant.watering_frequency_days or 3
    next_water = now + timedelta(days=w_freq)
    w_sched = WateringSchedule(
        plant_id=plant.id,
        frequency_days=w_freq,
        last_watered_date=now,
        next_watered_date=next_water,
        is_active=True
    )
    db.session.add(w_sched)
    
    # Fertilizer schedule (if configured)
    f_freq = plant.fertilizer_frequency_days
    if f_freq and f_freq > 0:
        next_fert = now + timedelta(days=f_freq)
        f_sched = FertilizerSchedule(
            plant_id=plant.id,
            fertilizer_type='Balanced Plant Fertilizer',
            frequency_days=f_freq,
            last_fertilized_date=now,
            next_fertilized_date=next_fert,
            is_active=True
        )
        db.session.add(f_sched)
        
    db.session.commit()
    return w_sched

def mark_plant_watered(plant_id, user_id, notes=''):
    """
    Marks a plant as watered, logs care history, updates schedule, and cleans up notifications.
    """
    plant = Plant.query.filter_by(id=plant_id, user_id=user_id).first()
    if not plant:
        return False, "Plant not found or unauthorized."
        
    now = datetime.utcnow()
    schedule = plant.watering_schedules.filter_by(is_active=True).first()
    
    freq = schedule.frequency_days if schedule else (plant.watering_frequency_days or 3)
    next_date = now + timedelta(days=freq)
    
    if schedule:
        schedule.last_watered_date = now
        schedule.next_watered_date = next_date
        schedule.snooze_until = None
    else:
        schedule = WateringSchedule(
            plant_id=plant.id,
            frequency_days=freq,
            last_watered_date=now,
            next_watered_date=next_date,
            is_active=True
        )
        db.session.add(schedule)
        
    # Log care activity
    activity = CareActivity(
        user_id=user_id,
        plant_id=plant.id,
        activity_type='Watering',
        completion_date=now,
        notes=notes or f"Watered {plant.name} on schedule."
    )
    db.session.add(activity)
    
    # Mark related notifications read
    Notification.query.filter_by(
        user_id=user_id,
        plant_id=plant.id,
        notification_type='watering_due'
    ).update({'is_read': True})
    
    db.session.commit()
    return True, f"Successfully marked {plant.name} as watered! Next due on {next_date.strftime('%b %d, %Y')}."

def mark_plant_fertilized(plant_id, user_id, fertilizer_type=None, notes=''):
    """
    Marks a plant as fertilized, logs care history, and updates schedule.
    """
    plant = Plant.query.filter_by(id=plant_id, user_id=user_id).first()
    if not plant:
        return False, "Plant not found or unauthorized."
        
    now = datetime.utcnow()
    schedule = plant.fertilizer_schedules.filter_by(is_active=True).first()
    
    freq = schedule.frequency_days if schedule else (plant.fertilizer_frequency_days or 14)
    next_date = now + timedelta(days=freq)
    
    if schedule:
        schedule.last_fertilized_date = now
        schedule.next_fertilized_date = next_date
        schedule.snooze_until = None
        if fertilizer_type:
            schedule.fertilizer_type = fertilizer_type
    else:
        schedule = FertilizerSchedule(
            plant_id=plant.id,
            fertilizer_type=fertilizer_type or 'Balanced Liquid Fertilizer',
            frequency_days=freq,
            last_fertilized_date=now,
            next_fertilized_date=next_date,
            is_active=True
        )
        db.session.add(schedule)
        
    # Log care activity
    activity = CareActivity(
        user_id=user_id,
        plant_id=plant.id,
        activity_type='Fertilizer',
        completion_date=now,
        notes=notes or f"Fertilized {plant.name} with {schedule.fertilizer_type}."
    )
    db.session.add(activity)
    
    # Mark related notifications read
    Notification.query.filter_by(
        user_id=user_id,
        plant_id=plant.id,
        notification_type='fertilizer_due'
    ).update({'is_read': True})
    
    db.session.commit()
    return True, f"Successfully marked {plant.name} as fertilized! Next due on {next_date.strftime('%b %d, %Y')}."

def snooze_reminder(schedule_type, schedule_id, user_id, days=1):
    """
    Snoozes watering or fertilizer reminder by specified days.
    """
    now = datetime.utcnow()
    snooze_target = now + timedelta(days=days)
    
    if schedule_type == 'watering':
        sched = WateringSchedule.query.join(Plant).filter(
            WateringSchedule.id == schedule_id,
            Plant.user_id == user_id
        ).first()
        if sched:
            sched.snooze_until = snooze_target
            db.session.commit()
            return True, f"Watering reminder snoozed until {snooze_target.strftime('%b %d')}."
    elif schedule_type == 'fertilizer':
        sched = FertilizerSchedule.query.join(Plant).filter(
            FertilizerSchedule.id == schedule_id,
            Plant.user_id == user_id
        ).first()
        if sched:
            sched.snooze_until = snooze_target
            db.session.commit()
            return True, f"Fertilizer reminder snoozed until {snooze_target.strftime('%b %d')}."
            
    return False, "Schedule not found or unauthorized."
