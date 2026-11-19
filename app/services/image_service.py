import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_image(file_storage, subfolder='plants'):
    """
    Saves an uploaded file to static/uploads/{subfolder} with a unique filename.
    Returns the relative path from static/ (e.g. 'uploads/plants/abc.jpg').
    """
    if not file_storage or file_storage.filename == '':
        return None
        
    if not allowed_file(file_storage.filename):
        raise ValueError('Invalid file format. Allowed formats: PNG, JPG, JPEG, WEBP.')
        
    ext = file_storage.filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}_{secure_filename(file_storage.filename)}"
    
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
    os.makedirs(upload_dir, exist_ok=True)
    
    dest_path = os.path.join(upload_dir, unique_name)
    file_storage.save(dest_path)
    
    return f"uploads/{subfolder}/{unique_name}"
