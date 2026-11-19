from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.forms import ProfileForm, ChangePasswordForm
from app.services.image_service import save_uploaded_image
from app.profile import profile_bp

@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def index():
    user = current_user
    profile_form = ProfileForm(obj=user)
    password_form = ChangePasswordForm()
    
    if 'update_profile' in request.form and profile_form.validate_on_submit():
        user.full_name = profile_form.full_name.data.strip()
        if profile_form.profile_image.data:
            uploaded = save_uploaded_image(profile_form.profile_image.data, subfolder='avatars')
            if uploaded:
                user.profile_image = uploaded
        db.session.commit()
        flash('Your profile details have been updated.', 'success')
        return redirect(url_for('profile.index'))
        
    return render_template('profile/index.html',
                           profile_form=profile_form,
                           password_form=password_form)

@profile_bp.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    user = current_user
    password_form = ChangePasswordForm()
    if password_form.validate_on_submit():
        if not user.check_password(password_form.current_password.data):
            flash('Current password entered is incorrect.', 'danger')
            return redirect(url_for('profile.index'))
            
        user.set_password(password_form.new_password.data)
        db.session.commit()
        flash('Password changed successfully!', 'success')
        return redirect(url_for('profile.index'))
        
    for field, errors in password_form.errors.items():
        for error in errors:
            flash(f"{field.replace('_', ' ').capitalize()}: {error}", 'danger')
            
    return redirect(url_for('profile.index'))
