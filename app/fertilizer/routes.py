from datetime import datetime, date, timedelta
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, FertilizerSchedule, CareActivity
from app.services.reminder_service import mark_plant_fertilized, snooze_reminder
from app.fertilizer import fertilizer_bp

@fertilizer_bp.route('/fertilizer')
@login_required
def index():
    user = current_user
    today = date.today()
    
    # Query all active fertilizer schedules for current user's plants
    schedules = FertilizerSchedule.query.join(Plant).filter(
        Plant.user_id == user.id,
        FertilizerSchedule.is_active == True
    ).all()
    
    due_today = []
    upcoming = []
    overdue = []
    
    for sched in schedules:
        target = sched.snooze_until or sched.next_fertilized_date
        target_date = target.date()
        
        if target_date < today:
            overdue.append(sched)
        elif target_date == today:
            due_today.append(sched)
        else:
            upcoming.append(sched)
            
    upcoming.sort(key=lambda s: (s.snooze_until or s.next_fertilized_date))
    overdue.sort(key=lambda s: (s.snooze_until or s.next_fertilized_date))
    
    # Recently completed fertilizer activities
    completed = CareActivity.query.filter_by(
        user_id=user.id,
        activity_type='Fertilizer'
    ).order_by(CareActivity.completion_date.desc()).limit(10).all()
    
    return render_template('fertilizer/index.html',
                           due_today=due_today,
                           upcoming=upcoming,
                           overdue=overdue,
                           completed=completed)

@fertilizer_bp.route('/fertilizer/<int:plant_id>/fertilize', methods=['POST'])
@login_required
def mark_fertilized(plant_id):
    fert_type = request.form.get('fertilizer_type', '').strip()
    notes = request.form.get('notes', '').strip()
    success, msg = mark_plant_fertilized(plant_id, current_user.id, fertilizer_type=fert_type, notes=notes)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('fertilizer.index'))

@fertilizer_bp.route('/fertilizer/<int:schedule_id>/snooze', methods=['POST'])
@login_required
def snooze(schedule_id):
    days = int(request.form.get('days', 2))
    success, msg = snooze_reminder('fertilizer', schedule_id, current_user.id, days=days)
    if success:
        flash(msg, 'info')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('fertilizer.index'))

@fertilizer_bp.route('/fertilizer/<int:schedule_id>/edit', methods=['POST'])
@login_required
def edit_schedule(schedule_id):
    sched = FertilizerSchedule.query.join(Plant).filter(
        FertilizerSchedule.id == schedule_id,
        Plant.user_id == current_user.id
    ).first_or_404()
    
    new_freq = int(request.form.get('frequency_days', 14))
    fert_type = request.form.get('fertilizer_type', '').strip()
    
    if new_freq > 0:
        sched.frequency_days = new_freq
        sched.plant.fertilizer_frequency_days = new_freq
        if fert_type:
            sched.fertilizer_type = fert_type
        last_date = sched.last_fertilized_date or datetime.utcnow()
        sched.next_fertilized_date = last_date + timedelta(days=new_freq)
        db.session.commit()
        flash(f'Fertilizer schedule for "{sched.plant.name}" updated.', 'success')
        
    return redirect(request.referrer or url_for('fertilizer.index'))
