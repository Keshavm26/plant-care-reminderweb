from datetime import datetime
from flask import render_template, request
from flask_login import login_required, current_user
from app.models import CareActivity, Plant
from app.history import history_bp

@history_bp.route('/history')
@login_required
def index():
    user = current_user
    query = CareActivity.query.filter_by(user_id=user.id)
    
    # Filter by plant
    plant_id = request.args.get('plant_id', type=int)
    if plant_id:
        query = query.filter_by(plant_id=plant_id)
        
    # Filter by activity type
    activity_type = request.args.get('activity_type', '').strip()
    if activity_type and activity_type != 'All':
        query = query.filter_by(activity_type=activity_type)
        
    # Filter by date range
    start_date = request.args.get('start_date')
    if start_date:
        try:
            dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(CareActivity.completion_date >= dt)
        except ValueError:
            pass
            
    end_date = request.args.get('end_date')
    if end_date:
        try:
            dt = datetime.strptime(end_date, '%Y-%m-%d')
            query = query.filter(CareActivity.completion_date <= dt)
        except ValueError:
            pass
            
    activities = query.order_by(CareActivity.completion_date.desc()).all()
    user_plants = user.plants.order_by(Plant.name.asc()).all()
    
    activity_types = ['All', 'Watering', 'Fertilizer', 'Health Check', 'Growth Log', 'Pruning', 'Repotting', 'Other']
    
    return render_template('history/index.html',
                           activities=activities,
                           user_plants=user_plants,
                           selected_plant_id=plant_id,
                           selected_type=activity_type or 'All',
                           activity_types=activity_types,
                           start_date=start_date or '',
                           end_date=end_date or '')
