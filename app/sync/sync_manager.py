# app/sync/sync_manager.py
import requests
import threading
import time
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from app.config import API_URL, SYNC_INTERVAL
from app.db.postgrey_handler import db_handler
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# requests ডিবাগ এনাবল করুন
import http.client as http_client
http_client.HTTPConnection.debuglevel = 1

# import requests
# from requests.packages.urllib3.exceptions import InsecureRequestWarning
# requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
# logger = logging.getLogger(__name__)

class SyncManager:
    def __init__(self):
        self.is_syncing = False
        self.last_sync_time = None
        self.sync_interval = SYNC_INTERVAL
        self.access_token = None
        self.refresh_token = None
        self.sync_thread = None
        self.running = False
        
    def set_access_token(self, token: str):
        """Set access token for API calls"""
        self.access_token = token
    
    def set_refresh_token(self, token: str):
        """Set refresh token"""
        self.refresh_token = token
    
    def login_to_api(self, email: str, password: str) -> bool:
        """Login to API to get access token (for initial sync)"""
        try:
            logger.info(f"Attempting API login for {email}")
            response = requests.post(
                f"{API_URL}/login/",
                json={"email": email, "password": password},
                timeout=10,
                verify=False  # Development only
            )
            
            logger.info(f"API Login Response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access')
                self.refresh_token = data.get('refresh')
                logger.info(f"API login successful, token received")
                return True
            else:
                logger.error(f"API login failed: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error during API login: {e}")
            return False
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout during API login: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during API login: {e}")
            return False
    
    def pull_data_from_server(self, endpoint: str, params: Optional[Dict] = None) -> Optional[List]:
        """Pull data from server API"""
        if not self.access_token:
            logger.error("No access token for API calls")
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            logger.info(f"Pulling data from {endpoint}...")
            
            response = requests.get(
                f"{API_URL}/{endpoint}/",
                headers=headers,
                params=params,
                timeout=30,
                verify=False
            )
            
            logger.info(f"Response from {endpoint}: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Received {len(data) if isinstance(data, list) else 1} records from {endpoint}")
                return data
            elif response.status_code == 401:
                logger.warning(f"Token expired for {endpoint}, attempting refresh...")
                if self.refresh_token():
                    # Retry with new token
                    headers["Authorization"] = f"Bearer {self.access_token}"
                    response = requests.get(
                        f"{API_URL}/{endpoint}/",
                        headers=headers,
                        params=params,
                        timeout=30,
                        verify=False
                    )
                    if response.status_code == 200:
                        return response.json()
            else:
                logger.error(f"API error {response.status_code} for {endpoint}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error pulling data from {endpoint}: {e}")
            return None
    
    def refresh_token(self) -> bool:
        """Refresh access token using refresh token"""
        if not self.refresh_token:
            logger.error("No refresh token available")
            return False
        
        try:
            response = requests.post(
                f"{API_URL}/token/refresh/",
                json={"refresh": self.refresh_token},
                timeout=10,
                verify=False
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access')
                logger.info("Token refreshed successfully")
                return True
            else:
                logger.error(f"Token refresh failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error refreshing token: {e}")
            return False
    
    def sync_roles(self) -> bool:
        """Sync roles from server to local"""
        logger.info("Starting roles sync...")
        roles = self.pull_data_from_server("roles")
        
        if roles and isinstance(roles, list):
            logger.info(f"Found {len(roles)} roles to sync")
            success_count = 0
            for role in roles:
                try:
                    if db_handler.save_role_data(role):
                        success_count += 1
                except Exception as e:
                    logger.error(f"Error saving role {role.get('id')}: {e}")
            
            logger.info(f"Roles sync completed: {success_count}/{len(roles)} saved")
            return success_count > 0
        else:
            logger.warning("No roles found or invalid response")
            return False
    
    def sync_users(self) -> bool:
        """Sync users from server to local"""
        logger.info("Starting users sync...")
        users = self.pull_data_from_server("users")
        
        if users and isinstance(users, list):
            logger.info(f"Found {len(users)} users to sync")
            success_count = 0
            for user in users:
                try:
                    # Save user and their role if exists
                    if 'role' in user and user['role']:
                        db_handler.save_role_data(user['role'])
                    
                    if db_handler.save_user_data(user):
                        success_count += 1
                except Exception as e:
                    logger.error(f"Error saving user {user.get('email')}: {e}")
            
            logger.info(f"Users sync completed: {success_count}/{len(users)} saved")
            return success_count > 0
        else:
            logger.warning("No users found or invalid response")
            return False
    
    def sync_user_settings(self) -> bool:
        """Sync user settings from server to local"""
        logger.info("Starting user settings sync...")
        settings = self.pull_data_from_server("user-settings")
        
        if settings and isinstance(settings, list):
            logger.info(f"Found {len(settings)} user settings to sync")
            success_count = 0
            for setting in settings:
                try:
                    if db_handler.save_user_settings(setting):
                        success_count += 1
                except Exception as e:
                    logger.error(f"Error saving user setting {setting.get('id')}: {e}")
            
            logger.info(f"User settings sync completed: {success_count}/{len(settings)} saved")
            return success_count > 0
        else:
            logger.warning("No user settings found or invalid response")
            return False
    
    def sync_user_permissions(self) -> bool:
        """Sync user permissions from server to local"""
        logger.info("Starting user permissions sync...")
        permissions = self.pull_data_from_server("users/permissions")
        
        if permissions and isinstance(permissions, list):
            logger.info(f"Found {len(permissions)} user permissions to sync")
            success_count = 0
            for perm in permissions:
                try:
                    if db_handler.save_user_permissions(perm):
                        success_count += 1
                except Exception as e:
                    logger.error(f"Error saving user permission {perm.get('id')}: {e}")
            
            logger.info(f"User permissions sync completed: {success_count}/{len(permissions)} saved")
            return success_count > 0
        else:
            logger.warning("No user permissions found or invalid response")
            return False
    
    def full_sync(self) -> bool:
        """Perform full sync from server"""
        if self.is_syncing:
            logger.warning("Sync already in progress")
            return False
        
        self.is_syncing = True
        logger.info("=" * 50)
        logger.info("STARTING FULL SYNC FROM SERVER")
        logger.info("=" * 50)
        
        try:
            # Sync in order
            success = True
            sync_results = []
            
            # 1. Sync roles first
            if self.sync_roles():
                sync_results.append("✅ Roles synced successfully")
            else:
                sync_results.append("❌ Roles sync failed")
                success = False
            
            # 2. Sync users (depends on roles)
            if self.sync_users():
                sync_results.append("✅ Users synced successfully")
            else:
                sync_results.append("❌ Users sync failed")
                success = False
            
            # 3. Sync user settings
            if self.sync_user_settings():
                sync_results.append("✅ User settings synced successfully")
            else:
                sync_results.append("❌ User settings sync failed")
                success = False
            
            # 4. Sync user permissions
            if self.sync_user_permissions():
                sync_results.append("✅ User permissions synced successfully")
            else:
                sync_results.append("❌ User permissions sync failed")
                success = False
            
            if success:
                self.last_sync_time = datetime.now()
                db_handler.set_app_config('last_sync_time', self.last_sync_time.isoformat())
                db_handler.set_app_config('last_sync_status', 'success')
                logger.info("✓ Full sync completed successfully")
            else:
                db_handler.set_app_config('last_sync_status', 'partial_failure')
                logger.warning("! Full sync completed with some failures")
            
            # Log summary
            logger.info("=" * 50)
            logger.info("SYNC SUMMARY")
            logger.info("=" * 50)
            for result in sync_results:
                logger.info(result)
            logger.info("=" * 50)
            
            return success
            
        except Exception as e:
            logger.error(f"Error during full sync: {e}")
            db_handler.set_app_config('last_sync_status', 'error')
            return False
        finally:
            self.is_syncing = False
    
    def quick_sync(self) -> bool:
        """Quick sync - only essential data"""
        logger.info("Starting quick sync...")
        
        try:
            # Just sync users for quick login
            return self.sync_users()
        except Exception as e:
            logger.error(f"Quick sync error: {e}")
            return False
    
    def start_auto_sync(self, interval: Optional[int] = None):
        """Start automatic syncing in background"""
        if interval:
            self.sync_interval = interval
        
        if self.running:
            logger.warning("Auto-sync already running")
            return
        
        self.running = True
        
        def sync_loop():
            logger.info(f"Auto-sync started with {self.sync_interval}s interval")
            
            while self.running:
                try:
                    if self.access_token:
                        self.full_sync()
                    else:
                        logger.warning("No access token for auto-sync")
                except Exception as e:
                    logger.error(f"Auto-sync error: {e}")
                
                # Wait for next sync interval
                for i in range(self.sync_interval):
                    if not self.running:
                        break
                    time.sleep(1)
        
        self.sync_thread = threading.Thread(target=sync_loop, daemon=True)
        self.sync_thread.start()
    
    def stop_auto_sync(self):
        """Stop automatic syncing"""
        self.running = False
        if self.sync_thread:
            self.sync_thread.join(timeout=5)
        logger.info("Auto-sync stopped")
    
    def check_server_status(self) -> bool:
        """Check if server is reachable"""
        try:
            response = requests.get(f"{API_URL}/", timeout=5, verify=False)
            logger.info(f"Server status check: {response.status_code}")
            return response.status_code in [200, 401, 403]
        except Exception as e:
            logger.error(f"Server status check failed: {e}")
            return False

# Global instance
sync_manager = SyncManager()