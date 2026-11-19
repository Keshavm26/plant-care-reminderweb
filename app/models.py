from datetime import datetime, date, timedelta
import json
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    profile_image = db.Column(db.String(255), default='default_avatar.png')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    plants = db.relationship('Plant', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    care_activities = db.relationship('CareActivity', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    push_subscriptions = db.relationship('PushSubscription', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    health_reports = db.relationship('PlantHealthReport', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    growth_records = db.relationship('GrowthRecord', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    preferences = db.relationship('UserPreference', backref='user', uselist=False, cascade='all, delete-orphan')
    reset_tokens = db.relationship('PasswordResetToken', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_or_create_preferences(self):
        if not self.preferences:
            pref = UserPreference(user_id=self.id)
            db.session.add(pref)
            db.session.commit()
            return pref
        return self.preferences

class UserPreference(db.Model):
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    watering_push_enabled = db.Column(db.Boolean, default=True)
    fertilizer_push_enabled = db.Column(db.Boolean, default=True)
    overdue_push_enabled = db.Column(db.Boolean, default=True)
    in_app_enabled = db.Column(db.Boolean, default=True)
    sound_enabled = db.Column(db.Boolean, default=True)
    sound_choice = db.Column(db.String(50), default='chime') # chime, bell, breeze
    theme = db.Column(db.String(20), default='light')
    demo_mode = db.Column(db.Boolean, default=True)

class PasswordResetToken(db.Model):
    __tablename__ = 'password_reset_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(128), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def is_valid(self):
        return self.used_at is None and datetime.utcnow() <= self.expires_at

class Plant(db.Model):
    __tablename__ = 'plants'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), default='Indoor Plants') # Indoor Plants, Outdoor Plants, Flowering Plants, Medicinal Plants, Succulents, Vegetable Plants
    species = db.Column(db.String(120), default='')
    photo_path = db.Column(db.String(255), default='default_plant.png')
    planting_date = db.Column(db.Date, default=date.today)
    location = db.Column(db.String(80), default='Indoor') # Indoor, Outdoor, Balcony, Greenhouse
    watering_frequency_days = db.Column(db.Integer, default=3)
    fertilizer_frequency_days = db.Column(db.Integer, default=14)
    sunlight = db.Column(db.String(80), default='Indirect Bright Light')
    soil_type = db.Column(db.String(100), default='Well-draining potting mix')
    notes = db.Column(db.Text, default='')
    health_status = db.Column(db.String(50), default='Healthy') # Healthy, Needs Attention, Critical
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    watering_schedules = db.relationship('WateringSchedule', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    fertilizer_schedules = db.relationship('FertilizerSchedule', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    care_activities = db.relationship('CareActivity', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    health_reports = db.relationship('PlantHealthReport', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    growth_records = db.relationship('GrowthRecord', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='plant', lazy='dynamic', cascade='all, delete-orphan')
    
    @property
    def current_watering_schedule(self):
        return self.watering_schedules.filter_by(is_active=True).first()

    @property
    def current_fertilizer_schedule(self):
        return self.fertilizer_schedules.filter_by(is_active=True).first()

    @property
    def last_watered_date(self):
        sched = self.current_watering_schedule
        return sched.last_watered_date if sched else None

    @property
    def next_watering_date(self):
        sched = self.current_watering_schedule
        return sched.next_watered_date if sched else None

    @property
    def last_fertilized_date(self):
        sched = self.current_fertilizer_schedule
        return sched.last_fertilized_date if sched else None

    @property
    def next_fertilizer_date(self):
        sched = self.current_fertilizer_schedule
        return sched.next_fertilized_date if sched else None

class PlantLibrary(db.Model):
    __tablename__ = 'plant_library'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    scientific_name = db.Column(db.String(150), default='')
    category = db.Column(db.String(80), nullable=False)
    photo_url = db.Column(db.String(255), default='default_plant.png')
    description = db.Column(db.Text, nullable=False)
    watering_guide = db.Column(db.Text, nullable=False)
    sunlight_guide = db.Column(db.Text, nullable=False)
    soil_guide = db.Column(db.Text, nullable=False)
    fertilizer_guide = db.Column(db.Text, nullable=False)
    care_tips = db.Column(db.Text, default='')
    default_watering_days = db.Column(db.Integer, default=3)
    default_fertilizer_days = db.Column(db.Integer, default=14)
    difficulty_level = db.Column(db.String(50), default='Easy') # Easy, Moderate, Advanced
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class WateringSchedule(db.Model):
    __tablename__ = 'watering_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False, index=True)
    frequency_days = db.Column(db.Integer, nullable=False, default=3)
    last_watered_date = db.Column(db.DateTime, default=datetime.utcnow)
    next_watered_date = db.Column(db.DateTime, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.String(255), default='')
    snooze_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def is_due_today(self):
        target = self.snooze_until or self.next_watered_date
        return target.date() == date.today()

    @property
    def is_overdue(self):
        target = self.snooze_until or self.next_watered_date
        return target.date() < date.today()

    @property
    def status_label(self):
        target = self.snooze_until or self.next_watered_date
        today = date.today()
        if target.date() < today:
            days = (today - target.date()).days
            return f"Overdue ({days}d)"
        elif target.date() == today:
            return "Due Today"
        else:
            days = (target.date() - today).days
            return f"In {days} days"

class FertilizerSchedule(db.Model):
    __tablename__ = 'fertilizer_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False, index=True)
    fertilizer_type = db.Column(db.String(120), default='Balanced Liquid Fertilizer (10-10-10)')
    frequency_days = db.Column(db.Integer, nullable=False, default=14)
    last_fertilized_date = db.Column(db.DateTime, default=datetime.utcnow)
    next_fertilized_date = db.Column(db.DateTime, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.String(255), default='')
    snooze_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def is_due_today(self):
        target = self.snooze_until or self.next_fertilized_date
        return target.date() == date.today()

    @property
    def is_overdue(self):
        target = self.snooze_until or self.next_fertilized_date
        return target.date() < date.today()

    @property
    def status_label(self):
        target = self.snooze_until or self.next_fertilized_date
        today = date.today()
        if target.date() < today:
            days = (today - target.date()).days
            return f"Overdue ({days}d)"
        elif target.date() == today:
            return "Due Today"
        else:
            days = (target.date() - today).days
            return f"In {days} days"

class CareActivity(db.Model):
    __tablename__ = 'care_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False, index=True)
    activity_type = db.Column(db.String(50), nullable=False) # Watering, Fertilizer, Health Check, Growth Log, Pruning, Repotting, Other
    completion_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    notes = db.Column(db.Text, default='')

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), default='watering_due') # watering_due, fertilizer_due, overdue, health_report, growth_update, system
    is_read = db.Column(db.Boolean, default=False, index=True)
    link_url = db.Column(db.String(255), default='/dashboard')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

class PushSubscription(db.Model):
    __tablename__ = 'push_subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    endpoint = db.Column(db.Text, unique=True, nullable=False)
    p256dh = db.Column(db.Text, nullable=False)
    auth = db.Column(db.Text, nullable=False)
    device_name = db.Column(db.String(100), default='Browser Device')
    user_agent = db.Column(db.Text, default='')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_used_at = db.Column(db.DateTime, default=datetime.utcnow)

class NotificationDeliveryLog(db.Model):
    __tablename__ = 'notification_delivery_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    notification_id = db.Column(db.Integer, db.ForeignKey('notifications.id'), nullable=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('push_subscriptions.id'), nullable=True)
    status = db.Column(db.String(50), nullable=False) # success, failed
    status_code = db.Column(db.Integer, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)

class PlantHealthReport(db.Model):
    __tablename__ = 'plant_health_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=True)
    image_path = db.Column(db.String(255), nullable=False)
    plant_name_identified = db.Column(db.String(120), default='')
    possible_problem = db.Column(db.String(150), default='Healthy or Indeterminate')
    confidence = db.Column(db.String(50), default='Medium')
    visible_symptoms_json = db.Column(db.Text, default='[]')
    possible_causes_json = db.Column(db.Text, default='[]')
    treatment_suggestions_json = db.Column(db.Text, default='[]')
    prevention_tips_json = db.Column(db.Text, default='[]')
    additional_observations_json = db.Column(db.Text, default='[]')
    supporting_sources_json = db.Column(db.Text, default='[]')
    is_demo_result = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def get_visible_symptoms(self):
        try: return json.loads(self.visible_symptoms_json or '[]')
        except: return []

    def get_possible_causes(self):
        try: return json.loads(self.possible_causes_json or '[]')
        except: return []

    def get_treatment_suggestions(self):
        try: return json.loads(self.treatment_suggestions_json or '[]')
        except: return []

    def get_prevention_tips(self):
        try: return json.loads(self.prevention_tips_json or '[]')
        except: return []

    def get_additional_observations(self):
        try: return json.loads(self.additional_observations_json or '[]')
        except: return []

    def get_supporting_sources(self):
        try: return json.loads(self.supporting_sources_json or '[]')
        except: return []

class GrowthRecord(db.Model):
    __tablename__ = 'growth_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False, index=True)
    photo_path = db.Column(db.String(255), nullable=False)
    observation_date = db.Column(db.Date, default=date.today)
    height_cm = db.Column(db.Float, nullable=True)
    growth_condition = db.Column(db.String(50), default='Good') # Excellent, Good, Average, Poor
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
