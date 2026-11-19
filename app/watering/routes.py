from datetime import datetime, date, timedelta
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, WateringSchedule, CareActivity
from app.services.reminder_service import mark_plant_watered, snooze_reminder
from app.watering import watering_bp

@watering_bp.route('/watering')
@login_required
def index():
    user = current_user
    today = date.today()
    
    # Query all active watering schedules for current user's plants
    schedules = WateringSchedule.query.join(Plant).filter(
        Plant.user_id == user.id,
        WateringSchedule.is_active == True
    ).all()
    
    due_today = []
    upcoming = []
    overdue = []
    
    for sched in schedules:
        target = sched.snooze_until or sched.next_watered_date
        target_date = target.date()
        
        if target_date < today:
            overdue.append(sched)
        elif target_date == today:
            due_today.append(sched)
        else:
            upcoming.append(sched)
            
    upcoming.sort(key=lambda s: (s.snooze_until or s.next_watered_date))
    overdue.sort(key=lambda s: (s.snooze_until or s.next_watered_date))
    
    # Recently completed watering activities
    completed = CareActivity.query.filter_by(
        user_id=user.id,
        activity_type='Watering'
    ).order_by(CareActivity.completion_date.desc()).limit(10).all()
    
    return render_template('watering/index.html',
                           due_today=due_today,
                           upcoming=upcoming,
                           overdue=overdue,
                           completed=completed)

@watering_bp.route('/watering/<int:plant_id>/water', methods=['POST'])
@login_required
def mark_watered(plant_id):
    notes = request.form.get('notes', '').strip()
    success, msg = mark_plant_watered(plant_id, current_user.id, notes=notes)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('watering.index'))

@watering_bp.route('/watering/<int:schedule_id>/snooze', methods=['POST'])
@login_required
def snooze(schedule_id):
    days = int(request.form.get('days', 1))
    success, msg = snooze_reminder('watering', schedule_id, current_user.id, days=days)
    if success:
        flash(msg, 'info')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('watering.index'))

@watering_bp.route('/watering/<int:schedule_id>/edit', methods=['POST'])
@login_required
def edit_schedule(schedule_id):
    sched = WateringSchedule.query.join(Plant).filter(
        WateringSchedule.id == schedule_id,
        Plant.user_id == current_user.id
    ).first_or_404()
    
    new_freq = int(request.form.get('frequency_days', 3))
    if new_freq > 0:
        sched.frequency_days = new_freq
        sched.plant.watering_frequency_days = new_freq
        # Recalculate next watering date from last watered date
        last_date = sched.last_watered_date or datetime.utcnow()
        sched.next_watered_date = last_date + timedelta(days=new_freq)
        db.session.commit()
        flash(f'Watering schedule for "{sched.plant.name}" updated to every {new_freq} days.', 'success')
        
    return redirect(request.referrer or url_for('watering.index'))
