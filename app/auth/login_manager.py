# app/auth/login_manager.py
from app.db.postgrey_handler import db_handler
from passlib.hash import django_pbkdf2_sha256
import logging
import datetime

logger = logging.getLogger(__name__)

def login(email: str, password: str):
    """Login using local PostgreSQL database"""
    # Initialize database if needed
    try:
        db_handler.init_tables()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        return {
            'success': False,
            'error': 'Database initialization failed',
            'is_online': False
        }
    
    # Verify credentials locally
    if db_handler.verify_credentials(email, password):
        user = db_handler.get_user_by_email(email)
        if user:
            # Update last login
            db_handler.update_last_login(email)
            
            # Store login state
            db_handler.set_app_config('last_login_email', email)
            db_handler.set_app_config('last_login_time', datetime.datetime.now().isoformat())
            
            logger.info(f"Local login successful for {email}")
            return {
                'success': True,
                'user': user,
                'is_online': False  # Always offline login
            }
    
    logger.warning(f"Local login failed for {email}")
    return {
        'success': False,
        'error': 'Invalid email or password',
        'is_online': False
    }

def logout(email: str):
    """Logout user"""
    db_handler.logout_user(email)
    return True