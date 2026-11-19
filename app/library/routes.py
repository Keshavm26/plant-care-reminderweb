from datetime import date
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import PlantLibrary, Plant
from app.services.reminder_service import create_initial_schedules
from app.library import library_bp

@library_bp.route('/library')
@login_required
def index():
    query = PlantLibrary.query
    
    # Search
    search = request.args.get('q', '').strip()
    if search:
        query = query.filter(
            PlantLibrary.name.ilike(f'%{search}%') |
            PlantLibrary.scientific_name.ilike(f'%{search}%') |
            PlantLibrary.description.ilike(f'%{search}%')
        )
        
    # Category filter
    category = request.args.get('category', '').strip()
    if category and category != 'All':
        query = query.filter_by(category=category)
        
    plants = query.order_by(PlantLibrary.name.asc()).all()
    
    categories = [
        'All', 'Indoor Plants', 'Outdoor Plants',
        'Flowering Plants', 'Medicinal Plants',
        'Succulents', 'Vegetable Plants'
    ]
    
    return render_template('library/index.html',
                           plants=plants,
                           search=search,
                           selected_category=category or 'All',
                           categories=categories)

@library_bp.route('/library/<int:item_id>')
@login_required
def detail(item_id):
    item = PlantLibrary.query.get_or_404(item_id)
    return render_template('library/detail.html', item=item)

@library_bp.route('/library/<int:item_id>/adopt', methods=['POST'])
@login_required
def adopt(item_id):
    item = PlantLibrary.query.get_or_404(item_id)
    custom_name = request.form.get('custom_name', '').strip() or item.name
    location = request.form.get('location', 'Indoor')
    
    plant = Plant(
        user_id=current_user.id,
        name=custom_name,
        category=item.category,
        species=item.scientific_name,
        photo_path=item.photo_url,
        planting_date=date.today(),
        location=location,
        watering_frequency_days=item.default_watering_days,
        fertilizer_frequency_days=item.default_fertilizer_days,
        sunlight=item.sunlight_guide[:80],
        soil_type=item.soil_guide[:100],
        notes=f"Added from PlantCare Botanical Library. {item.care_tips[:200]}",
        health_status='Healthy'
    )
    db.session.add(plant)
    db.session.commit()
    
    create_initial_schedules(plant)
    flash(f'Awesome! "{plant.name}" has been added to your collection with recommended care intervals.', 'success')
    return redirect(url_for('plants.detail', plant_id=plant.id))
