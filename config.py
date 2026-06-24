import os
import re
from unicodedata import normalize

GEMINI_API_KEY = "AQ.Ab8RN6LFSJxhFEe4ABK57K3lQ6lp6Z79XQdB87eIuniCX8pOvA"
GEMINI_MODEL = "gemini-1.5-flash"
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024

def init_upload_folder():
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def secure_filename(filename):
    filename = normalize('NFKD', filename).encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'[^a-zA-Z0-9._-]', '_', filename)