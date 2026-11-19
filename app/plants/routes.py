from datetime import datetime, date
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, WateringSchedule, FertilizerSchedule, CareActivity, GrowthRecord, PlantHealthReport
from app.forms import PlantForm
from app.services.image_service import save_uploaded_image
from app.services.reminder_service import create_initial_schedules, mark_plant_watered, mark_plant_fertilized
from app.plants import plants_bp

@plants_bp.route('/plants')
@login_required
def index():
    query = Plant.query.filter_by(user_id=current_user.id)
    
    # Search
    search = request.args.get('q', '').strip()
    if search:
        query = query.filter(Plant.name.ilike(f'%{search}%') | Plant.species.ilike(f'%{search}%'))
        
    # Category filter
    category = request.args.get('category', '').strip()
    if category and category != 'All':
        query = query.filter_by(category=category)
        
    # Sorting
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'name':
        query = query.order_by(Plant.name.asc())
    elif sort_by == 'oldest':
        query = query.order_by(Plant.created_at.asc())
    elif sort_by == 'health':
        query = query.order_by(Plant.health_status.asc())
    else: # newest
        query = query.order_by(Plant.created_at.desc())
        
    plants = query.all()
    view_mode = request.args.get('view', 'grid')
    
    categories = [
        'All', 'Indoor Plants', 'Outdoor Plants',
        'Flowering Plants', 'Medicinal Plants',
        'Succulents', 'Vegetable Plants'
    ]
    
    return render_template('plants/index.html',
                           plants=plants,
                           search=search,
                           selected_category=category or 'All',
                           categories=categories,
                           sort_by=sort_by,
                           view_mode=view_mode)

@plants_bp.route('/plants/add', methods=['GET', 'POST'])
@login_required
def add():
    form = PlantForm()
    if form.validate_on_submit():
        # Handle custom watering frequency
        freq_str = form.watering_frequency.data
        if freq_str == 'custom':
            watering_days = form.custom_watering_days.data or 3
        else:
            watering_days = int(freq_str)
            
        fert_freq = int(form.fertilizer_frequency.data or 0)
        
        # Handle photo upload
        photo_path = 'images/default_plant.png'
        if form.photo.data:
            try:
                uploaded = save_uploaded_image(form.photo.data, subfolder='plants')
                if uploaded:
                    photo_path = uploaded
            except Exception as e:
                flash(f'Photo upload notice: {e}', 'warning')
                
        plant = Plant(
            user_id=current_user.id,
            name=form.name.data.strip(),
            category=form.category.data,
            species=form.species.data.strip() if form.species.data else '',
            photo_path=photo_path,
            planting_date=form.planting_date.data or date.today(),
            location=form.location.data,
            watering_frequency_days=watering_days,
            fertilizer_frequency_days=fert_freq,
            sunlight=form.sunlight.data,
            soil_type=form.soil_type.data,
            notes=form.notes.data.strip() if form.notes.data else '',
            health_status='Healthy'
        )
        db.session.add(plant)
        db.session.commit()
        
        # Create recurring schedules automatically
        create_initial_schedules(plant)
        
        # Record initial adoption activity
        activity = CareActivity(
            user_id=current_user.id,
            plant_id=plant.id,
            activity_type='Other',
            completion_date=datetime.utcnow(),
            notes=f"Added {plant.name} to my botanical collection."
        )
        db.session.add(activity)
        db.session.commit()
        
        flash(f'Wonderful! "{plant.name}" has been added with an automated watering schedule.', 'success')
        return redirect(url_for('plants.index'))
        
    return render_template('plants/add.html', form=form)

@plants_bp.route('/plants/<int:plant_id>')
@login_required
def detail(plant_id):
    plant = Plant.query.filter_by(id=plant_id, user_id=current_user.id).first_or_404()
    w_sched = plant.current_watering_schedule
    f_sched = plant.current_fertilizer_schedule
    activities = plant.care_activities.order_by(CareActivity.completion_date.desc()).limit(10).all()
    growth_records = plant.growth_records.order_by(GrowthRecord.observation_date.desc()).all()
    health_reports = plant.health_reports.order_by(PlantHealthReport.created_at.desc()).limit(5).all()
    
    return render_template('plants/detail.html',
                           plant=plant,
                           w_sched=w_sched,
                           f_sched=f_sched,
                           activities=activities,
                           growth_records=growth_records,
                           health_reports=health_reports)

@plants_bp.route('/plants/<int:plant_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(plant_id):
    plant = Plant.query.filter_by(id=plant_id, user_id=current_user.id).first_or_404()
    form = PlantForm(obj=plant)
    
    if request.method == 'GET':
        if str(plant.watering_frequency_days) in ['1', '2', '3', '5', '7', '10', '14']:
            form.watering_frequency.data = str(plant.watering_frequency_days)
        else:
            form.watering_frequency.data = 'custom'
            form.custom_watering_days.data = plant.watering_frequency_days
        form.fertilizer_frequency.data = str(plant.fertilizer_frequency_days)
        
    if form.validate_on_submit():
        plant.name = form.name.data.strip()
        plant.category = form.category.data
        plant.species = form.species.data.strip() if form.species.data else ''
        plant.planting_date = form.planting_date.data or plant.planting_date
        plant.location = form.location.data
        plant.sunlight = form.sunlight.data
        plant.soil_type = form.soil_type.data
        plant.notes = form.notes.data.strip() if form.notes.data else ''
        
        freq_str = form.watering_frequency.data
        new_w_freq = form.custom_watering_days.data if freq_str == 'custom' else int(freq_str)
        plant.watering_frequency_days = new_w_freq
        
        new_f_freq = int(form.fertilizer_frequency.data or 0)
        plant.fertilizer_frequency_days = new_f_freq
        
        # Update active schedules
        w_sched = plant.current_watering_schedule
        if w_sched and w_sched.frequency_days != new_w_freq:
            w_sched.frequency_days = new_w_freq
            
        f_sched = plant.current_fertilizer_schedule
        if f_sched and f_sched.frequency_days != new_f_freq:
            f_sched.frequency_days = new_f_freq
            
        if form.photo.data:
            uploaded = save_uploaded_image(form.photo.data, subfolder='plants')
            if uploaded:
                plant.photo_path = uploaded
                
        db.session.commit()
        flash(f'Plant details for "{plant.name}" updated successfully.', 'success')
        return redirect(url_for('plants.detail', plant_id=plant.id))
        
    return render_template('plants/edit.html', form=form, plant=plant)

@plants_bp.route('/plants/<int:plant_id>/delete', methods=['POST'])
@login_required
def delete(plant_id):
    plant = Plant.query.filter_by(id=plant_id, user_id=current_user.id).first_or_404()
    plant_name = plant.name
    db.session.delete(plant)
    db.session.commit()
    flash(f'Plant "{plant_name}" and its care schedules have been removed.', 'info')
    return redirect(url_for('plants.index'))

@plants_bp.route('/plants/<int:plant_id>/quick-water', methods=['POST'])
@login_required
def quick_water(plant_id):
    success, msg = mark_plant_watered(plant_id, current_user.id)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('plants.index'))

@plants_bp.route('/plants/<int:plant_id>/quick-fertilize', methods=['POST'])
@login_required
def quick_fertilize(plant_id):
    success, msg = mark_plant_fertilized(plant_id, current_user.id)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(request.referrer or url_for('plants.index'))
