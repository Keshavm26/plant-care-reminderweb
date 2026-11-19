from datetime import datetime, date
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, GrowthRecord, CareActivity
from app.services.image_service import save_uploaded_image
from app.growth import growth_bp

@growth_bp.route('/growth')
@login_required
def index():
    user = current_user
    plants = user.plants.order_by(Plant.name.asc()).all()
    selected_id = request.args.get('plant_id', type=int)
    
    selected_plant = None
    if selected_id:
        selected_plant = Plant.query.filter_by(id=selected_id, user_id=user.id).first()
    if not selected_plant and plants:
        selected_plant = plants[0]
        
    records = []
    initial_photo = None
    latest_photo = None
    
    if selected_plant:
        records = selected_plant.growth_records.order_by(GrowthRecord.observation_date.asc()).all()
        initial_photo = selected_plant.photo_path
        if records:
            latest_photo = records[-1].photo_path
        else:
            latest_photo = initial_photo
            
    return render_template('growth/index.html',
                           plants=plants,
                           selected_plant=selected_plant,
                           records=records,
                           initial_photo=initial_photo,
                           latest_photo=latest_photo)

@growth_bp.route('/growth/add', methods=['POST'])
@login_required
def add_record():
    user = current_user
    plant_id = request.form.get('plant_id', type=int)
    plant = Plant.query.filter_by(id=plant_id, user_id=user.id).first_or_404()
    
    obs_date_str = request.form.get('observation_date')
    obs_date = date.today()
    if obs_date_str:
        try:
            obs_date = datetime.strptime(obs_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
            
    height_cm = request.form.get('height_cm')
    height_val = float(height_cm) if height_cm and height_cm.strip() else None
    
    growth_condition = request.form.get('growth_condition', 'Good')
    notes = request.form.get('notes', '').strip()
    
    photo_file = request.files.get('photo')
    if not photo_file or photo_file.filename == '':
        flash('Please upload a growth photograph.', 'warning')
        return redirect(url_for('growth.index', plant_id=plant.id))
        
    try:
        photo_rel = save_uploaded_image(photo_file, subfolder='growth')
        
        record = GrowthRecord(
            user_id=user.id,
            plant_id=plant.id,
            photo_path=photo_rel,
            observation_date=obs_date,
            height_cm=height_val,
            growth_condition=growth_condition,
            notes=notes,
            created_at=datetime.utcnow()
        )
        db.session.add(record)
        
        # Log care activity
        act = CareActivity(
            user_id=user.id,
            plant_id=plant.id,
            activity_type='Growth Log',
            completion_date=datetime.utcnow(),
            notes=f"Logged growth: {growth_condition} condition. Height: {height_val} cm." if height_val else f"Logged growth: {growth_condition} condition."
        )
        db.session.add(act)
        db.session.commit()
        
        flash(f'Growth observation added for {plant.name}!', 'success')
    except Exception as e:
        flash(f'Could not save growth record: {e}', 'danger')
        
    return redirect(url_for('growth.index', plant_id=plant.id))

@growth_bp.route('/api/growth/<int:plant_id>/chart-data')
@login_required
def chart_data(plant_id):
    plant = Plant.query.filter_by(id=plant_id, user_id=current_user.id).first_or_404()
    records = plant.growth_records.order_by(GrowthRecord.observation_date.asc()).all()
    
    labels = []
    heights = []
    for r in records:
        if r.height_cm is not None:
            labels.append(r.observation_date.strftime('%b %d, %Y'))
            heights.append(r.height_cm)
            
    return jsonify({
        'labels': labels,
        'heights': heights,
        'plant_name': plant.name
    })
