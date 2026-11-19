from flask import Blueprint
smart_watering_bp = Blueprint('smart_watering', __name__)
from app.smart_watering import routes
