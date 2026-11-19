from flask import Blueprint
growth_bp = Blueprint('growth', __name__)
from app.growth import routes
