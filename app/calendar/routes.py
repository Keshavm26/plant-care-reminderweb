from datetime import datetime, date, timedelta
from flask import render_template, jsonify, request
from flask_login import login_required, current_user
from app.models import Plant, WateringSchedule, FertilizerSchedule, CareActivity
from app.calendar import calendar_bp

@calendar_bp.route('/calendar')
@login_required
def index():
    return render_template('calendar/index.html')

@calendar_bp.route('/api/calendar/events')
@login_required
def get_events():
    """
    Returns FullCalendar compatible event feed loaded from actual database schedules & care history.
    """
    user = current_user
    events = []
    
    # 1. Scheduled Watering events
    watering_schedules = WateringSchedule.query.join(Plant).filter(
        Plant.user_id == user.id,
        WateringSchedule.is_active == True
    ).all()
    
    for sched in watering_schedules:
        target = sched.snooze_until or sched.next_watered_date
        plant = sched.plant
        events.append({
            'id': f"water_{sched.id}",
            'title': f"💧 Water {plant.name}",
            'start': target.strftime('%Y-%m-%d'),
            'allDay': True,
            'backgroundColor': '#174C35', # Forest Green
            'borderColor': '#123D2B',
            'textColor': '#FFFFFF',
            'extendedProps': {
                'type': 'Watering',
                'plant_id': plant.id,
                'plant_name': plant.name,
                'schedule_id': sched.id,
                'frequency': f"Every {sched.frequency_days} days",
                'is_overdue': target.date() < date.today(),
                'status': sched.status_label
            }
        })
        
    # 2. Scheduled Fertilizer events
    fertilizer_schedules = FertilizerSchedule.query.join(Plant).filter(
        Plant.user_id == user.id,
        FertilizerSchedule.is_active == True
    ).all()
    
    for sched in fertilizer_schedules:
        target = sched.snooze_until or sched.next_fertilized_date
        plant = sched.plant
        events.append({
            'id': f"fert_{sched.id}",
            'title': f"🌿 Fertilize {plant.name}",
            'start': target.strftime('%Y-%m-%d'),
            'allDay': True,
            'backgroundColor': '#2E7D32', # Botanical Leaf
            'borderColor': '#1B5E20',
            'textColor': '#FFFFFF',
            'extendedProps': {
                'type': 'Fertilizer',
                'plant_id': plant.id,
                'plant_name': plant.name,
                'schedule_id': sched.id,
                'fertilizer_type': sched.fertilizer_type,
                'is_overdue': target.date() < date.today(),
                'status': sched.status_label
            }
        })
        
    # 3. Past Completed Care Activities
    past_activities = CareActivity.query.filter_by(user_id=user.id).order_by(CareActivity.completion_date.desc()).limit(50).all()
    for act in past_activities:
        icon = '💧' if act.activity_type == 'Watering' else ('🌿' if act.activity_type == 'Fertilizer' else '🌱')
        events.append({
            'id': f"act_{act.id}",
            'title': f"✓ {icon} {act.plant.name} ({act.activity_type})",
            'start': act.completion_date.strftime('%Y-%m-%d'),
            'allDay': True,
            'backgroundColor': '#A8BFA3', # Sage Green
            'borderColor': '#778078',
            'textColor': '#26332B',
            'extendedProps': {
                'type': 'Completed',
                'activity_type': act.activity_type,
                'plant_name': act.plant.name,
                'notes': act.notes or 'Completed'
            }
        })
        
    return jsonify(events)
