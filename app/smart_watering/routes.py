from datetime import datetime, date
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, CareActivity
from app.smart_watering import smart_watering_bp

@smart_watering_bp.route('/smart-watering', methods=['GET', 'POST'])
@login_required
def index():
    user = current_user
    plants = user.plants.order_by(Plant.name.asc()).all()
    
    selected_plant = None
    soil_condition = None
    recommendation = None
    explanation = None
    action_type = None
    
    if request.method == 'POST':
        plant_id = request.form.get('plant_id', type=int)
        soil_condition = request.form.get('soil_condition', '').strip().lower() # dry, moist, wet
        
        if plant_id:
            selected_plant = Plant.query.filter_by(id=plant_id, user_id=user.id).first()
            
        if selected_plant and soil_condition:
            category = (selected_plant.category or '').lower()
            last_watered = selected_plant.last_watered_date
            today = date.today()
            days_since = (today - last_watered.date()).days if last_watered else 999
            freq = selected_plant.watering_frequency_days or 3
            
            # Decision engine
            if soil_condition == 'wet':
                recommendation = "Avoid watering now"
                action_type = "danger"
                explanation = (
                    f"The soil around your {selected_plant.name} is currently saturated with moisture. "
                    f"Adding water at this stage risks depleting root zone oxygen and encouraging fungal root rot. "
                    f"Ensure proper pot drainage and allow the soil medium to dry naturally."
                )
            elif soil_condition == 'moist':
                if 'succulent' in category or 'cacti' in category:
                    recommendation = "Wait and check later"
                    action_type = "warning"
                    explanation = (
                        f"As a succulent/cactus, {selected_plant.name} requires complete drying between waterings. "
                        f"Since the soil is still slightly moist, wait another 3 to 5 days before testing again."
                    )
                elif days_since >= freq:
                    recommendation = "Wait and check later (Inspect in 24 hours)"
                    action_type = "info"
                    explanation = (
                        f"Although {days_since} days have elapsed since last watering, the root ball still retains adequate moisture. "
                        f"Re-check the top 2 inches tomorrow before irrigating."
                    )
                else:
                    recommendation = "Wait and check later"
                    action_type = "info"
                    explanation = (
                        f"Soil moisture is in the optimal buffer range for {selected_plant.name}. "
                        f"The plant has plenty of available water. No hydration needed today."
                    )
            elif soil_condition == 'dry':
                if 'succulent' in category and days_since < (freq - 2):
                    recommendation = "Wait and check later"
                    action_type = "warning"
                    explanation = (
                        f"Succulents tolerate drought well. Although surface soil is dry, verify deep roots before watering."
                    )
                else:
                    recommendation = "Water may be needed"
                    action_type = "success"
                    explanation = (
                        f"The soil is thoroughly dry and {days_since} day(s) have passed since the previous watering. "
                        f"{selected_plant.name} is ready for thorough root hydration. Water until runoff flows freely through drainage holes."
                    )
                    
    return render_template('smart_watering/index.html',
                           plants=plants,
                           selected_plant=selected_plant,
                           soil_condition=soil_condition,
                           recommendation=recommendation,
                           explanation=explanation,
                           action_type=action_type)

@smart_watering_bp.route('/smart-watering/save-decision', methods=['POST'])
@login_required
def save_decision():
    plant_id = request.form.get('plant_id', type=int)
    recommendation = request.form.get('recommendation', '')
    condition = request.form.get('soil_condition', '')
    
    plant = Plant.query.filter_by(id=plant_id, user_id=current_user.id).first_or_404()
    
    act = CareActivity(
        user_id=current_user.id,
        plant_id=plant.id,
        activity_type='Other',
        completion_date=datetime.utcnow(),
        notes=f"Smart Soil Decision: Observed {condition.upper()} soil. Decision: {recommendation}."
    )
    db.session.add(act)
    db.session.commit()
    
    flash(f'Smart watering observation recorded for {plant.name}.', 'info')
    return redirect(url_for('smart_watering.index'))
