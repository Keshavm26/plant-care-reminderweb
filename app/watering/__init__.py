from flask import Blueprint
watering_bp = Blueprint('watering', __name__)
from app.watering import routes
