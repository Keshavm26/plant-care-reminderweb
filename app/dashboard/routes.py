from datetime import datetime, date, timedelta
from flask import render_template, redirect, url_for, request
from flask_login import login_required, current_user
from app.dashboard import dashboard_bp
from app.models import Plant, WateringSchedule, FertilizerSchedule, CareActivity

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    user = current_user
    today = date.today()
    next_week = today + timedelta(days=7)
    
    # User's plants
    plants = user.plants.order_by(Plant.created_at.desc()).all()
    total_plants = len(plants)
    
    healthy_plants = sum(1 for p in plants if p.health_status == 'Healthy')
    
    # Today's tasks (Watering & Fertilizer)
    today_tasks = []
    plants_needing_water_count = 0
    upcoming_tasks_count = 0
    
    # Active watering schedules
    for plant in plants:
        w_sched = plant.current_watering_schedule
        if w_sched:
            target = w_sched.snooze_until or w_sched.next_watered_date
            if target.date() <= today:
                plants_needing_water_count += 1
                today_tasks.append({
                    'id': w_sched.id,
                    'type': 'Watering',
                    'plant': plant,
                    'is_overdue': target.date() < today,
                    'due_label': 'Overdue' if target.date() < today else 'Due Today',
                    'action_url': url_for('watering.mark_watered', plant_id=plant.id)
                })
            elif today < target.date() <= next_week:
                upcoming_tasks_count += 1
                
        f_sched = plant.current_fertilizer_schedule
        if f_sched:
            target = f_sched.snooze_until or f_sched.next_fertilized_date
            if target.date() <= today:
                today_tasks.append({
                    'id': f_sched.id,
                    'type': 'Fertilizer',
                    'plant': plant,
                    'is_overdue': target.date() < today,
                    'due_label': 'Overdue' if target.date() < today else 'Due Today',
                    'action_url': url_for('fertilizer.mark_fertilized', plant_id=plant.id)
                })
            elif today < target.date() <= next_week:
                upcoming_tasks_count += 1
                
    # Upcoming care list (next 5)
    upcoming_care = []
    for plant in plants:
        w_sched = plant.current_watering_schedule
        if w_sched:
            target = w_sched.snooze_until or w_sched.next_watered_date
            if target.date() > today:
                upcoming_care.append({
                    'plant': plant,
                    'type': 'Watering',
                    'target_date': target.date(),
                    'days_away': (target.date() - today).days
                })
        f_sched = plant.current_fertilizer_schedule
        if f_sched:
            target = f_sched.snooze_until or f_sched.next_fertilized_date
            if target.date() > today:
                upcoming_care.append({
                    'plant': plant,
                    'type': 'Fertilizer',
                    'target_date': target.date(),
                    'days_away': (target.date() - today).days
                })
    upcoming_care.sort(key=lambda x: x['target_date'])
    upcoming_care = upcoming_care[:5]
    
    # Recent activities (last 5)
    recent_activities = user.care_activities.order_by(CareActivity.completion_date.desc()).limit(6).all()
    
    return render_template('dashboard/index.html',
                           plants=plants,
                           total_plants=total_plants,
                           plants_needing_water=plants_needing_water_count,
                           upcoming_tasks_count=upcoming_tasks_count,
                           healthy_plants=healthy_plants,
                           today_tasks=today_tasks,
                           upcoming_care=upcoming_care,
                           recent_activities=recent_activities)
