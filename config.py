import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

# Ensure instance directory exists
os.makedirs(BASE_DIR / 'instance', exist_ok=True)

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'plantcare-super-secret-botanical-key-2026')
    # Normalize postgres:// or postgresql:// -> postgresql+psycopg2:// for SQLAlchemy 2.1+
    _raw_db_url = os.getenv('DATABASE_URL', '')
    if _raw_db_url.startswith('postgres://'):
        _raw_db_url = _raw_db_url.replace('postgres://', 'postgresql+psycopg2://', 1)
    elif _raw_db_url.startswith('postgresql://'):
        _raw_db_url = _raw_db_url.replace('postgresql://', 'postgresql+psycopg2://', 1)

    # On Windows SQLite URI with 3 or 4 slashes:
    db_path = (BASE_DIR / 'instance' / 'plantcare.db').as_posix()
    SQLALCHEMY_DATABASE_URI = _raw_db_url or f"sqlite:///{db_path}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True} if _raw_db_url else {}
    
    # Uploads
    UPLOAD_FOLDER = str(BASE_DIR / 'app' / 'static' / 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}
    
    # Web Push / VAPID
    VAPID_PUBLIC_KEY = os.getenv('VAPID_PUBLIC_KEY', '')
    VAPID_PRIVATE_KEY = os.getenv('VAPID_PRIVATE_KEY', '')
    VAPID_CLAIM_EMAIL = os.getenv('VAPID_CLAIM_EMAIL', 'mailto:admin@plantcare.local')
    
    # AI & Search APIs
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GOOGLE_SEARCH_API_KEY = os.getenv('GOOGLE_SEARCH_API_KEY', '')
    GOOGLE_SEARCH_CX = os.getenv('GOOGLE_SEARCH_CX', '')
    
    # Scheduler
    SCHEDULER_INTERVAL_SECONDS = int(os.getenv('SCHEDULER_INTERVAL_SECONDS', '60'))
    DEMO_MODE = os.getenv('DEMO_MODE', 'True').lower() in ('true', '1', 't')

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    UPLOAD_FOLDER = str(BASE_DIR / 'tests' / 'test_uploads')
