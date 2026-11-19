from flask import Blueprint
fertilizer_bp = Blueprint('fertilizer', __name__)
from app.fertilizer import routes
