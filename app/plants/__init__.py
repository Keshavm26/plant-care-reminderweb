from flask import Blueprint
plants_bp = Blueprint('plants', __name__)
from app.plants import routes
