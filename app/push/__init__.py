from flask import Blueprint
push_bp = Blueprint('push', __name__)
from app.push import routes
