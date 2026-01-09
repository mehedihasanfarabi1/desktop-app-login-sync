# debug_sync.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
logging.basicConfig(level=logging.DEBUG)

from app.db.postgrey_handler import db_handler
from app.sync.sync_manager import sync_manager

def debug_sync():
    print("=" * 50)
    print("DEBUG SYNC SCRIPT")
    print("=" * 50)
    
    # 1. Initialize database
    print("1. Initializing database...")
    try:
        db_handler.init_tables()
        print("✓ Database initialized")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return
    
    # 2. Check local users
    print("\n2. Checking local users...")
    try:
        conn = db_handler.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM "user"')
        count = cursor.fetchone()['count']
        print(f"✓ Local users found: {count}")
        cursor.close()
    except Exception as e:
        print(f"✗ Error checking local users: {e}")
    
    # 3. Test server connection
    print("\n3. Testing server connection...")
    if sync_manager.check_server_status():
        print("✓ Server is reachable")
    else:
        print("✗ Server is not reachable")
        return
    
    # 4. Test API login
    print("\n4. Testing API login...")
    email = input("Enter email: ").strip()
    password = input("Enter password: ").strip()
    
    if sync_manager.login_to_api(email, password):
        print("✓ API login successful")
        print(f"Access token: {sync_manager.access_token[:50]}...")
    else:
        print("✗ API login failed")
        return
    
    # 5. Test sync
    print("\n5. Testing sync...")
    print("5.1 Syncing roles...")
    if sync_manager.sync_roles():
        print("✓ Roles sync successful")
    else:
        print("✗ Roles sync failed")
    
    print("\n5.2 Syncing users...")
    if sync_manager.sync_users():
        print("✓ Users sync successful")
    else:
        print("✗ Users sync failed")
    
    print("\n5.3 Checking local users after sync...")
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM "user"')
        count = cursor.fetchone()['count']
        print(f"✓ Local users after sync: {count}")
        
        # Show some users
        cursor.execute('SELECT email, fullname FROM "user" LIMIT 5')
        users = cursor.fetchall()
        print("\nSample users:")
        for user in users:
            print(f"  - {user['email']} ({user['fullname']})")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 50)
    print("DEBUG COMPLETED")
    print("=" * 50)

if __name__ == "__main__":
    debug_sync()