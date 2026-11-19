from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import PushSubscription, UserPreference
from app.forms import ChangePasswordForm
from app.settings import settings_bp

@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def index():
    user = current_user
    pref = user.get_or_create_preferences()
    subscriptions = PushSubscription.query.filter_by(user_id=user.id, is_active=True).all()
    password_form = ChangePasswordForm()
    
    if request.method == 'POST' and 'update_preferences' in request.form:
        pref.watering_push_enabled = 'watering_push_enabled' in request.form
        pref.fertilizer_push_enabled = 'fertilizer_push_enabled' in request.form
        pref.overdue_push_enabled = 'overdue_push_enabled' in request.form
        pref.in_app_enabled = 'in_app_enabled' in request.form
        pref.sound_enabled = 'sound_enabled' in request.form
        pref.sound_choice = request.form.get('sound_choice', 'chime')
        pref.theme = request.form.get('theme', 'light')
        pref.demo_mode = 'demo_mode' in request.form
        
        db.session.commit()
        flash('Preferences saved successfully!', 'success')
        return redirect(url_for('settings.index'))
        
    return render_template('settings/index.html',
                           pref=pref,
                           subscriptions=subscriptions,
                           password_form=password_form)

@settings_bp.route('/settings/remove-device/<int:device_id>', methods=['POST'])
@login_required
def remove_device(device_id):
    sub = PushSubscription.query.filter_by(id=device_id, user_id=current_user.id).first_or_404()
    sub.is_active = False
    db.session.commit()
    flash(f'Device "{sub.device_name}" removed.', 'info')
    return redirect(url_for('settings.index'))
