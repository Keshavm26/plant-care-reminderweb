import os
import json
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Plant, PlantHealthReport, CareActivity
from app.services.image_service import save_uploaded_image
from app.services.plant_health_service import analyze_plant_health
from app.health import health_bp

@health_bp.route('/health', methods=['GET', 'POST'])
@login_required
def index():
    user = current_user
    user_plants = user.plants.order_by(Plant.name.asc()).all()
    analysis_result = None
    supporting_sources = []
    is_demo_result = False
    saved_report = None
    
    if request.method == 'POST':
        plant_id = request.form.get('plant_id')
        plant_id = int(plant_id) if plant_id and plant_id.isdigit() else None
        
        custom_name = request.form.get('custom_plant_name', '').strip()
        symptoms_desc = request.form.get('symptoms_description', '').strip()
        
        photo_file = request.files.get('photo')
        if not photo_file or photo_file.filename == '':
            flash('Please upload a clear photograph of your plant or leaf.', 'warning')
            return render_template('health/index.html', user_plants=user_plants)
            
        try:
            rel_path = save_uploaded_image(photo_file, subfolder='health')
            abs_path = os.path.join(current_app.static_folder, rel_path)
            
            # Plant name lookup
            p_name = custom_name
            if plant_id:
                sel_p = Plant.query.filter_by(id=plant_id, user_id=user.id).first()
                if sel_p:
                    p_name = sel_p.name
                    
            result_data, sources, is_demo = analyze_plant_health(
                image_abs_path=abs_path,
                user_entered_name=p_name,
                symptom_description=symptoms_desc
            )
            
            analysis_result = result_data
            supporting_sources = sources
            is_demo_result = is_demo
            
            # Automatically save health report to database
            report = PlantHealthReport(
                user_id=user.id,
                plant_id=plant_id,
                image_path=rel_path,
                plant_name_identified=result_data.get('plant_name', p_name),
                possible_problem=result_data.get('possible_problem', 'Health Assessment'),
                confidence=result_data.get('confidence', 'Medium'),
                visible_symptoms_json=json.dumps(result_data.get('visible_symptoms', [])),
                possible_causes_json=json.dumps(result_data.get('possible_causes', [])),
                treatment_suggestions_json=json.dumps(result_data.get('treatment_suggestions', [])),
                prevention_tips_json=json.dumps(result_data.get('prevention_tips', [])),
                additional_observations_json=json.dumps(result_data.get('additional_observations', [])),
                supporting_sources_json=json.dumps(sources),
                is_demo_result=is_demo,
                created_at=datetime.utcnow()
            )
            db.session.add(report)
            
            # Record care activity
            if plant_id:
                act = CareActivity(
                    user_id=user.id,
                    plant_id=plant_id,
                    activity_type='Health Check',
                    completion_date=datetime.utcnow(),
                    notes=f"AI Health Diagnostic: {report.possible_problem} (Confidence: {report.confidence})"
                )
                db.session.add(act)
                
            db.session.commit()
            saved_report = report
            
            flash('Plant health analysis completed successfully and saved to your health records.', 'success')
            
        except Exception as e:
            flash(f'An error occurred during plant health analysis: {e}', 'danger')
            
    return render_template('health/index.html',
                           user_plants=user_plants,
                           analysis_result=analysis_result,
                           supporting_sources=supporting_sources,
                           is_demo_result=is_demo_result,
                           saved_report=saved_report)

@health_bp.route('/health/reports')
@login_required
def reports_list():
    reports = PlantHealthReport.query.filter_by(user_id=current_user.id).order_by(PlantHealthReport.created_at.desc()).all()
    return render_template('health/reports_list.html', reports=reports)

@health_bp.route('/health/reports/<int:report_id>')
@login_required
def report_detail(report_id):
    report = PlantHealthReport.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
    return render_template('health/report_detail.html', report=report)
