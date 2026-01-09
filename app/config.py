# app/config.py
import os

# API Configuration
API_BASE_URL = "http://127.0.0.1:8000"
API_URL = f"{API_BASE_URL}/api"

# Local PostgreSQL Configuration
LOCAL_DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "desktop_app_db",
    "user": "postgres",
    "password": "1234"  
}

# Server Database Configuration (for reference only)
SERVER_DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5432,
    "database": "erp_project_db",
    "user": "postgres",
    "password": "1234"
}

# Sync Configuration
SYNC_INTERVAL = 300  # 5 minutes (seconds)

# Application Configuration
APP_NAME = "Desktop Application"
APP_VERSION = "1.0.0"
COMPANY_NAME = "Legend IT Solution"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")

# Create directories
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Logging Configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'standard'
        },
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOG_DIR, 'app.log'),
            'formatter': 'standard'
        },
    },
    'loggers': {
        '': {
            'handlers': ['default', 'file'],
            'level': 'INFO',
            'propagate': True
        }
    }
}