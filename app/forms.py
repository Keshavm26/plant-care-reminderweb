from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, IntegerField, FloatField, TextAreaField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange

class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[DataRequired(), Email(check_deliverability=False)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegisterForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email Address', validators=[DataRequired(), Email(check_deliverability=False)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, message='Password must be at least 6 characters long')])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    terms = BooleanField('I agree to the Terms & Community Guidelines', validators=[DataRequired(message='You must accept the terms')])
    submit = SubmitField('Create Account')

class ForgotPasswordForm(FlaskForm):
    email = StringField('Account Email', validators=[DataRequired(), Email(check_deliverability=False)])
    submit = SubmitField('Request Password Reset')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('New Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm New Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Reset Password')

class PlantForm(FlaskForm):
    name = StringField('Plant Name', validators=[DataRequired(), Length(max=120)])
    category = SelectField('Category', choices=[
        ('Indoor Plants', 'Indoor Plants'),
        ('Outdoor Plants', 'Outdoor Plants'),
        ('Flowering Plants', 'Flowering Plants'),
        ('Medicinal Plants', 'Medicinal Plants'),
        ('Succulents', 'Succulents & Cacti'),
        ('Vegetable Plants', 'Vegetable Plants & Herbs')
    ], validators=[DataRequired()])
    species = StringField('Botanical / Species Name (Optional)', validators=[Optional(), Length(max=120)])
    photo = FileField('Plant Photograph', validators=[Optional(), FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Images only (.jpg, .jpeg, .png, .webp)')])
    planting_date = DateField('Planting / Adoption Date', validators=[Optional()])
    location = SelectField('Location', choices=[
        ('Indoor', 'Indoor (Living room, Bedroom, Office)'),
        ('Balcony', 'Balcony / Patio'),
        ('Outdoor Garden', 'Outdoor Garden / Yard'),
        ('Greenhouse', 'Greenhouse / Terrarium')
    ], validators=[DataRequired()])
    watering_frequency = SelectField('Watering Frequency', choices=[
        ('1', 'Every day (1 day)'),
        ('2', 'Every 2 days'),
        ('3', 'Every 3 days'),
        ('5', 'Every 5 days'),
        ('7', 'Every week (7 days)'),
        ('10', 'Every 10 days'),
        ('14', 'Every 2 weeks (14 days)'),
        ('custom', 'Custom Interval (days)')
    ], default='3', validators=[DataRequired()])
    custom_watering_days = IntegerField('Custom Watering Days', validators=[Optional(), NumberRange(min=1, max=90)])
    fertilizer_frequency = SelectField('Fertilizer Frequency', choices=[
        ('7', 'Every week (7 days)'),
        ('14', 'Every 2 weeks (14 days)'),
        ('30', 'Every month (30 days)'),
        ('60', 'Every 2 months (60 days)'),
        ('90', 'Every season (90 days)'),
        ('0', 'No regular fertilizer needed')
    ], default='14', validators=[DataRequired()])
    fertilizer_type = StringField('Fertilizer Type', default='Balanced Organic Liquid Fertilizer (10-10-10)', validators=[Optional(), Length(max=120)])
    sunlight = SelectField('Sunlight Requirement', choices=[
        ('Full Direct Sun', 'Full Direct Sun (6+ hours)'),
        ('Indirect Bright Light', 'Indirect Bright Light (Near bright window)'),
        ('Partial Shade', 'Partial Shade / Filtered Light'),
        ('Low Light', 'Low Light Tolerant')
    ], default='Indirect Bright Light', validators=[DataRequired()])
    soil_type = SelectField('Soil Type', choices=[
        ('Well-draining potting mix', 'Standard Well-Draining Potting Soil'),
        ('Succulent / Cactus gritty mix', 'Succulent & Cactus Gritty Mix'),
        ('Rich organic compost mix', 'Rich Organic Compost Mix'),
        ('Peat moss & perlite aerated mix', 'Peat Moss & Perlite Aerated Mix'),
        ('Moisture-retaining loamy soil', 'Moisture-Retaining Loamy Soil')
    ], default='Well-draining potting mix', validators=[DataRequired()])
    notes = TextAreaField('Plant Notes & Care Details', validators=[Optional()])
    submit = SubmitField('Save Plant')

class ProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    profile_image = FileField('Change Avatar', validators=[Optional(), FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Images only')])
    submit = SubmitField('Update Profile')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm New Password', validators=[DataRequired(), EqualTo('new_password', message='Passwords must match')])
    submit = SubmitField('Change Password')

class GrowthRecordForm(FlaskForm):
    plant_id = SelectField('Select Plant', coerce=int, validators=[DataRequired()])
    photo = FileField('Growth Photograph', validators=[DataRequired(), FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Images only')])
    observation_date = DateField('Observation Date', validators=[DataRequired()])
    height_cm = FloatField('Plant Height (cm, optional)', validators=[Optional(), NumberRange(min=0.1, max=1000)])
    growth_condition = SelectField('Growth Condition', choices=[
        ('Excellent', 'Excellent – Vigorous & flourishing'),
        ('Good', 'Good – Steady growth & healthy foliage'),
        ('Average', 'Average – Stable, no noticeable growth'),
        ('Poor', 'Poor – Sluggish or stressed')
    ], default='Good', validators=[DataRequired()])
    notes = TextAreaField('Observations & Growth Milestones', validators=[Optional()])
    submit = SubmitField('Save Growth Record')

class SmartWateringForm(FlaskForm):
    plant_id = SelectField('Select Plant to Inspect', coerce=int, validators=[DataRequired()])
    soil_condition = SelectField('Observed Soil Condition', choices=[
        ('dry', 'Dry Soil (Dry to 2 inches depth, light color, feels dusty)'),
        ('moist', 'Slightly Moist Soil (Cool to touch, sticks slightly, spongy)'),
        ('wet', 'Wet Soil (Saturated, dark color, muddy or visible moisture)')
    ], validators=[DataRequired()])
    submit = SubmitField('Get Smart Recommendation')
