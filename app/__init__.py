import os
from flask import Flask
from config import Config
from app.extensions import db, login_manager, csrf
from app.services.scheduler_service import init_scheduler

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Ensure static upload subfolders exist
    upload_base = app.config.get('UPLOAD_FOLDER')
    if upload_base:
        os.makedirs(os.path.join(upload_base, 'plants'), exist_ok=True)
        os.makedirs(os.path.join(upload_base, 'health'), exist_ok=True)
        os.makedirs(os.path.join(upload_base, 'growth'), exist_ok=True)
        os.makedirs(os.path.join(upload_base, 'avatars'), exist_ok=True)
        
    # Register blueprints
    from app.auth import auth_bp
    from app.dashboard import dashboard_bp
    from app.plants import plants_bp
    from app.library import library_bp
    from app.watering import watering_bp
    from app.fertilizer import fertilizer_bp
    from app.calendar import calendar_bp
    from app.notifications import notifications_bp
    from app.push import push_bp
    from app.history import history_bp
    from app.health import health_bp
    from app.smart_watering import smart_watering_bp
    from app.growth import growth_bp
    from app.profile import profile_bp
    from app.settings import settings_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(plants_bp)
    app.register_blueprint(library_bp)
    app.register_blueprint(watering_bp)
    app.register_blueprint(fertilizer_bp)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(push_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(smart_watering_bp)
    app.register_blueprint(growth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(settings_bp)
    
    # Context processor for global template variables
    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        from app.services.notification_service import get_unread_count
        unread_count = 0
        user_pref = None
        if current_user.is_authenticated:
            try:
                unread_count = get_unread_count(current_user.id)
                user_pref = current_user.get_or_create_preferences()
            except Exception:
                pass
        return {
            'app_brand': 'PlantCare',
            'app_tagline': 'Your plants, your care, their happy growth.',
            'unread_notifications_count': unread_count,
            'user_pref': user_pref,
            'demo_mode': app.config.get('DEMO_MODE', True)
        }
        
    # Initialize background scheduler in non-testing mode
    if not app.config.get('TESTING', False) and os.environ.get('WERKZEUG_RUN_MAIN') != 'false':
        try:
            init_scheduler(app)
        except Exception as e:
            app.logger.warning(f"Could not start scheduler in current thread: {e}")
            
    # Auto-initialize and seed database if newly deployed
    if not app.config.get('TESTING', False):
        try:
            with app.app_context():
                db.create_all()
                from app.models import PlantLibrary
                if not PlantLibrary.query.first():
                    from seed import seed_database
                    seed_database(app)
        except Exception as e:
            app.logger.warning(f"Database auto-init notice: {e}")
            
    return app
