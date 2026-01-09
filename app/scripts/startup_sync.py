# scripts/startup_sync.py
#!/usr/bin/env python3
"""
Run this script before starting the main application
to pre-sync data from server.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
logging.basicConfig(level=logging.INFO)

from app.db.postgrey_handler import db_handler
from app.sync.sync_manager import sync_manager
from app.config import API_URL
import requests

def check_and_sync():
    print("=" * 50)
    print("PRE-STARTUP SYNC SCRIPT")
    print("=" * 50)
    
    # 1. Initialize database
    print("1. Initializing database...")
    try:
        db_handler.init_tables()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False
    
    # 2. Check server
    print("\n2. Checking server...")
    try:
        response = requests.get(f"{API_URL}/", timeout=5, verify=False)
        if response.status_code in [200, 401, 403]:
            print("✅ Server is reachable")
        else:
            print(f"❌ Server responded with {response.status_code}")
            return False
    except:
        print("❌ Server is not reachable")
        return False
    
    # 3. Check for stored credentials
    print("\n3. Checking for stored credentials...")
    email = db_handler.get_app_config('last_login_email')
    password = db_handler.get_app_config('stored_password')
    
    if email and password:
        print(f"✅ Found stored credentials for {email}")
        
        # 4. Attempt sync
        print("\n4. Attempting sync...")
        if sync_manager.login_to_api(email, password):
            print("✅ API login successful")
            
            if sync_manager.full_sync():
                print("✅ Sync completed successfully")
                return True
            else:
                print("❌ Sync failed")
                return False
        else:
            print("❌ API login failed")
            return False
    else:
        print("ℹ️ No stored credentials found")
        print("ℹ️ Sync will happen on first manual login")
        return True

if __name__ == "__main__":
    success = check_and_sync()
    
    print("\n" + "=" * 50)
    if success:
        print("PRE-STARTUP COMPLETED SUCCESSFULLY")
    else:
        print("PRE-STARTUP COMPLETED WITH ERRORS")
    print("=" * 50)
    
    sys.exit(0 if success else 1)