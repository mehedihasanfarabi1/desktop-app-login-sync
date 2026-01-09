# app/startup.py
import logging
import threading
import time
from app.db.postgrey_handler import db_handler
from app.sync.sync_manager import sync_manager
from app.config import API_URL
import requests

logger = logging.getLogger(__name__)

class StartupManager:
    def __init__(self):
        self.initialized = False
        self.sync_completed = False
        self.sync_in_progress = False
        
    def initialize(self):
        """Initialize application on startup"""
        try:
            logger.info("=" * 50)
            logger.info("APPLICATION STARTUP INITIALIZATION")
            logger.info("=" * 50)
            
            # 1. Initialize database tables
            logger.info("Step 1: Initializing database tables...")
            db_handler.init_tables()
            logger.info("OK Database tables initialized")
            
            # 2. Check if we have any users locally
            logger.info("Step 2: Checking local users...")
            has_users = self.check_local_users()

            if has_users:
                logger.info("OK Local users found")
            else:
                logger.info("No local users found, creating demo user...")
                self.create_demo_user()
                logger.info("Demo user created successfully")
            
            # 3. Try to sync from server if possible
            logger.info("Step 3: Checking server availability...")
            if self.check_server_available():
                logger.info("OK Server is available")
                
                # Check for stored credentials
                stored_email = db_handler.get_app_config('last_login_email')
                stored_password = db_handler.get_app_config('stored_password')
                
                if stored_email and stored_password:
                    logger.info("Found stored credentials, attempting auto-sync...")
                    self.start_background_sync()
                else:
                    logger.info("No stored credentials found")
            else:
                logger.info("FAIL Server is not available")
                
            self.initialized = True
            logger.info("=" * 50)
            logger.info("APPLICATION INITIALIZATION COMPLETED")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            raise
            
    def check_local_users(self) -> bool:
        """Check if we have any users in local database"""
        try:
            conn = db_handler.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) as count FROM "user" WHERE is_deleted = FALSE')
            count = cursor.fetchone()['count']
            cursor.close()
            
            return count > 0
            
        except Exception as e:
            logger.error(f"Error checking local users: {e}")
            return False
            
    def check_server_available(self) -> bool:
        """Check if server API is reachable"""
        try:
            response = requests.get(f"{API_URL}/", timeout=5, verify=False)
            return response.status_code in [200, 401, 403]
        except Exception as e:
            logger.debug(f"Server check failed: {e}")
            return False
            
    def start_background_sync(self):
        """Start background sync thread"""
        if self.sync_in_progress:
            return
            
        self.sync_in_progress = True
        
        def sync_thread():
            try:
                logger.info("Background sync thread started")
                
                # Get stored credentials
                stored_email = db_handler.get_app_config('last_login_email')
                stored_password = db_handler.get_app_config('stored_password')
                
                if stored_email and stored_password:
                    # Try to login with stored credentials
                    logger.info(f"Attempting auto-login for {stored_email}")
                    
                    if sync_manager.login_to_api(stored_email, stored_password):
                        logger.info("Auto-login successful, starting sync...")
                        
                        # Perform sync
                        if sync_manager.full_sync():
                            logger.info("Auto-sync completed successfully")
                            self.sync_completed = True
                        else:
                            logger.warning("Auto-sync failed")
                    else:
                        logger.warning("Auto-login failed")
                else:
                    logger.info("No stored credentials for auto-sync")
                    
            except Exception as e:
                logger.error(f"Background sync error: {e}")
            finally:
                self.sync_in_progress = False
                logger.info("Background sync thread finished")
                
        thread = threading.Thread(target=sync_thread, daemon=True)
        thread.start()
        
    def get_status(self):
        """Get startup status for UI"""
        try:
            return {
                'initialized': self.initialized,
                'sync_in_progress': self.sync_in_progress,
                'sync_completed': self.sync_completed,
                'has_local_users': self.check_local_users()
            }
        except:
            return {
                'initialized': False,
                'sync_in_progress': False,
                'sync_completed': False,
                'has_local_users': False
            }

    def create_demo_user(self):
        """Create a demo user for first-time setup"""
        try:
            from datetime import datetime
            from passlib.hash import django_pbkdf2_sha256
            
            password_hash = django_pbkdf2_sha256.hash('legend@Admin#15')
            
            demo_user = {
                'email': 'legendit@gmail.com',
                'password': password_hash,
                'fullname': 'Legend User',
                'username': 'legendit',
                'is_active': True,
                'is_superuser': True,
                'is_staff': True,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            user_id = db_handler.save_user_data(demo_user)
            
            if user_id:
                logger.info(f"Demo user created with ID: {user_id}")
                return True
            else:
                logger.error("Failed to create demo user")
                return False
                
        except Exception as e:
            logger.error(f"Error creating demo user: {e}")
            return False

# Global instance
startup_manager = StartupManager()