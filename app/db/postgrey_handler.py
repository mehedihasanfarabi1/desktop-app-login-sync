# app/db/postgrey_handler.py
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import sql
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from app.config import LOCAL_DB_CONFIG
import logging

logger = logging.getLogger(__name__)

class PostgreyHandler:
    def __init__(self):
        self.config = LOCAL_DB_CONFIG
        self.connection = None
        
    def get_connection(self):
        """Get connection to local PostgreSQL"""
        if self.connection is None or self.connection.closed:
            self.connection = psycopg2.connect(
                host=self.config["host"],
                port=self.config["port"],
                database=self.config["database"],
                user=self.config["user"],
                password=self.config["password"],
                cursor_factory=RealDictCursor
            )
        return self.connection
    
    def close_connection(self):
        """Close the connection"""
        if self.connection and not self.connection.closed:
            self.connection.close()
            self.connection = None
    
    def init_tables(self):
        """Initialize all required tables in local PostgreSQL"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 1. Roles Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users_role (
                    id BIGSERIAL PRIMARY KEY,
                    name VARCHAR(100) UNIQUE,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    created_by BIGINT,
                    updated_by BIGINT,
                    is_deleted BOOLEAN DEFAULT FALSE,
                    deleted_at TIMESTAMP,
                    deleted_by BIGINT,
                    _key VARCHAR(255) UNIQUE,
                    last_sync TIMESTAMP,
                    is_dirty BOOLEAN DEFAULT FALSE,
                    server_id BIGINT  -- For mapping with server
                )
            """)
            
            # 2. Users Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS "user" (
                    id BIGSERIAL PRIMARY KEY,
                    role_id BIGINT,
                    fullname VARCHAR(100),
                    username VARCHAR(100),
                    email VARCHAR(100) UNIQUE,
                    password VARCHAR(255),
                    phone VARCHAR(20),
                    address TEXT,
                    gender VARCHAR(50),
                    last_login TIMESTAMP,
                    is_logged_in BOOLEAN DEFAULT FALSE,
                    is_active BOOLEAN DEFAULT TRUE,
                    is_staff BOOLEAN DEFAULT FALSE,
                    is_superuser BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    created_by BIGINT,
                    updated_by BIGINT,
                    is_deleted BOOLEAN DEFAULT FALSE,
                    deleted_at TIMESTAMP,
                    deleted_by BIGINT,
                    _key VARCHAR(255) UNIQUE,
                    last_sync TIMESTAMP,
                    is_dirty BOOLEAN DEFAULT FALSE,
                    server_id BIGINT,
                    FOREIGN KEY (role_id) REFERENCES users_role(id)
                )
            """)
            
            # 3. User Settings Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_setting (
                    id BIGSERIAL PRIMARY KEY,
                    user_id BIGINT,
                    item_per_page INTEGER DEFAULT 50,
                    theme VARCHAR(30) DEFAULT 'full',
                    lang VARCHAR(16) DEFAULT 'en',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    created_by BIGINT,
                    updated_by BIGINT,
                    is_deleted BOOLEAN DEFAULT FALSE,
                    deleted_at TIMESTAMP,
                    deleted_by BIGINT,
                    _key VARCHAR(255) UNIQUE,
                    last_sync TIMESTAMP,
                    is_dirty BOOLEAN DEFAULT FALSE,
                    server_id BIGINT,
                    FOREIGN KEY (user_id) REFERENCES "user"(id) ON DELETE CASCADE
                )
            """)
            
            # 4. User Permissions Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_permissions (
                    id BIGSERIAL PRIMARY KEY,
                    user_id BIGINT,
                    role_id BIGINT,
                    companies JSONB DEFAULT '[]',
                    business_types JSONB DEFAULT '{}',
                    factories JSONB DEFAULT '{}',
                    user_module JSONB DEFAULT '{}',
                    settings_module JSONB DEFAULT '{}',
                    essential_setting_module JSONB DEFAULT '{}',
                    project_setting_module JSONB DEFAULT '{}',
                    product_module JSONB DEFAULT '{}',
                    company_module JSONB DEFAULT '{}',
                    party_module JSONB DEFAULT '{}',
                    booking_module JSONB DEFAULT '{}',
                    loan_module JSONB DEFAULT '{}',
                    pallot_module JSONB DEFAULT '{}',
                    delivery_module JSONB DEFAULT '{}',
                    ledger_module JSONB DEFAULT '{}',
                    hr_module JSONB DEFAULT '{}',
                    accounts_module JSONB DEFAULT '{}',
                    inventory_module JSONB DEFAULT '{}',
                    sr_module JSONB DEFAULT '{}',
                    account_setting_module JSONB DEFAULT '{}',
                    bank_setting_module JSONB DEFAULT '{}',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    created_by BIGINT,
                    updated_by BIGINT,
                    is_deleted BOOLEAN DEFAULT FALSE,
                    deleted_at TIMESTAMP,
                    deleted_by BIGINT,
                    _key VARCHAR(255) UNIQUE,
                    last_sync TIMESTAMP,
                    is_dirty BOOLEAN DEFAULT FALSE,
                    server_id BIGINT,
                    FOREIGN KEY (user_id) REFERENCES "user"(id) ON DELETE CASCADE,
                    FOREIGN KEY (role_id) REFERENCES users_role(id)
                )
            """)
            
            # 5. Sync Log Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sync_log (
                    id BIGSERIAL PRIMARY KEY,
                    table_name VARCHAR(100),
                    record_id BIGINT,
                    operation VARCHAR(20),
                    local_id BIGINT,
                    server_id BIGINT,
                    data JSONB,
                    status VARCHAR(50) DEFAULT 'pending',
                    error_message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    synced_at TIMESTAMP,
                    retry_count INTEGER DEFAULT 0
                )
            """)
            
            # 6. App Configuration Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS app_config (
                    key VARCHAR(100) PRIMARY KEY,
                    value TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_user_email 
                ON "user"(email) WHERE is_deleted = FALSE
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_sync_log_status 
                ON sync_log(status)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_user_is_active 
                ON "user"(is_active) WHERE is_deleted = FALSE
            """)
            
            conn.commit()
            logger.info("All tables initialized successfully")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error initializing tables: {e}")
            raise
        finally:
            cursor.close()
    
    def save_user_data(self, user_data: Dict[str, Any]) -> Optional[int]:
        """Save or update user data from server"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Check if user exists by server_id or email
            cursor.execute("""
                SELECT id FROM "user" 
                WHERE server_id = %s OR email = %s
                LIMIT 1
            """, (user_data.get('id'), user_data.get('email')))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing user
                cursor.execute("""
                    UPDATE "user" SET
                        role_id = %s,
                        fullname = %s,
                        username = %s,
                        email = %s,
                        password = %s,
                        phone = %s,
                        address = %s,
                        gender = %s,
                        last_login = %s,
                        is_logged_in = %s,
                        is_active = %s,
                        is_staff = %s,
                        is_superuser = %s,
                        created_at = %s,
                        updated_at = %s,
                        created_by = %s,
                        updated_by = %s,
                        is_deleted = %s,
                        deleted_at = %s,
                        deleted_by = %s,
                        _key = %s,
                        last_sync = %s,
                        server_id = %s
                    WHERE id = %s
                    RETURNING id
                """, (
                    user_data.get('role_id'),
                    user_data.get('fullname'),
                    user_data.get('username'),
                    user_data.get('email'),
                    user_data.get('password'),
                    user_data.get('phone'),
                    user_data.get('address'),
                    user_data.get('gender'),
                    user_data.get('last_login'),
                    user_data.get('is_logged_in', False),
                    user_data.get('is_active', True),
                    user_data.get('is_staff', False),
                    user_data.get('is_superuser', False),
                    user_data.get('created_at'),
                    user_data.get('updated_at'),
                    user_data.get('created_by'),
                    user_data.get('updated_by'),
                    user_data.get('is_deleted', False),
                    user_data.get('deleted_at'),
                    user_data.get('deleted_by'),
                    user_data.get('_key'),
                    datetime.now(),
                    user_data.get('id'),
                    existing['id']
                ))
            else:
                # Insert new user
                cursor.execute("""
                    INSERT INTO "user" (
                        role_id, fullname, username, email, password, phone, address,
                        gender, last_login, is_logged_in, is_active, is_staff, is_superuser,
                        created_at, updated_at, created_by, updated_by, is_deleted,
                        deleted_at, deleted_by, _key, last_sync, server_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    user_data.get('role_id'),
                    user_data.get('fullname'),
                    user_data.get('username'),
                    user_data.get('email'),
                    user_data.get('password'),
                    user_data.get('phone'),
                    user_data.get('address'),
                    user_data.get('gender'),
                    user_data.get('last_login'),
                    user_data.get('is_logged_in', False),
                    user_data.get('is_active', True),
                    user_data.get('is_staff', False),
                    user_data.get('is_superuser', False),
                    user_data.get('created_at'),
                    user_data.get('updated_at'),
                    user_data.get('created_by'),
                    user_data.get('updated_by'),
                    user_data.get('is_deleted', False),
                    user_data.get('deleted_at'),
                    user_data.get('deleted_by'),
                    user_data.get('_key'),
                    datetime.now(),
                    user_data.get('id')
                ))
            
            user_id = cursor.fetchone()['id']
            
            # Save role if exists in user_data
            if 'role' in user_data and user_data['role']:
                self.save_role_data(user_data['role'])
            
            conn.commit()
            return user_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving user data: {e}")
            return None
        finally:
            cursor.close()
    
    def save_role_data(self, role_data: Dict[str, Any]) -> Optional[int]:
        """Save or update role data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id FROM users_role 
                WHERE server_id = %s OR name = %s
                LIMIT 1
            """, (role_data.get('id'), role_data.get('name')))
            
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute("""
                    UPDATE users_role SET
                        name = %s,
                        created_at = %s,
                        updated_at = %s,
                        created_by = %s,
                        updated_by = %s,
                        is_deleted = %s,
                        deleted_at = %s,
                        deleted_by = %s,
                        _key = %s,
                        last_sync = %s,
                        server_id = %s
                    WHERE id = %s
                    RETURNING id
                """, (
                    role_data.get('name'),
                    role_data.get('created_at'),
                    role_data.get('updated_at'),
                    role_data.get('created_by'),
                    role_data.get('updated_by'),
                    role_data.get('is_deleted', False),
                    role_data.get('deleted_at'),
                    role_data.get('deleted_by'),
                    role_data.get('_key'),
                    datetime.now(),
                    role_data.get('id'),
                    existing['id']
                ))
            else:
                cursor.execute("""
                    INSERT INTO users_role (
                        name, created_at, updated_at, created_by, updated_by,
                        is_deleted, deleted_at, deleted_by, _key, last_sync, server_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    role_data.get('name'),
                    role_data.get('created_at'),
                    role_data.get('updated_at'),
                    role_data.get('created_by'),
                    role_data.get('updated_by'),
                    role_data.get('is_deleted', False),
                    role_data.get('deleted_at'),
                    role_data.get('deleted_by'),
                    role_data.get('_key'),
                    datetime.now(),
                    role_data.get('id')
                ))
            
            role_id = cursor.fetchone()['id']
            conn.commit()
            return role_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving role data: {e}")
            return None
        finally:
            cursor.close()
    
    def save_user_permissions(self, permission_data: Dict[str, Any]) -> Optional[int]:
        """Save or update user permissions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id FROM user_permissions 
                WHERE server_id = %s OR (user_id = %s AND role_id = %s)
                LIMIT 1
            """, (
                permission_data.get('id'),
                permission_data.get('user'),
                permission_data.get('role')
            ))
            
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute("""
                    UPDATE user_permissions SET
                        user_id = %s,
                        role_id = %s,
                        companies = %s,
                        business_types = %s,
                        factories = %s,
                        user_module = %s,
                        settings_module = %s,
                        essential_setting_module = %s,
                        project_setting_module = %s,
                        product_module = %s,
                        company_module = %s,
                        party_module = %s,
                        booking_module = %s,
                        loan_module = %s,
                        pallot_module = %s,
                        delivery_module = %s,
                        ledger_module = %s,
                        hr_module = %s,
                        accounts_module = %s,
                        inventory_module = %s,
                        sr_module = %s,
                        account_setting_module = %s,
                        bank_setting_module = %s,
                        created_at = %s,
                        updated_at = %s,
                        created_by = %s,
                        updated_by = %s,
                        is_deleted = %s,
                        deleted_at = %s,
                        deleted_by = %s,
                        _key = %s,
                        last_sync = %s,
                        server_id = %s
                    WHERE id = %s
                    RETURNING id
                """, (
                    permission_data.get('user'),
                    permission_data.get('role'),
                    json.dumps(permission_data.get('companies', [])),
                    json.dumps(permission_data.get('business_types', {})),
                    json.dumps(permission_data.get('factories', {})),
                    json.dumps(permission_data.get('user_module', {})),
                    json.dumps(permission_data.get('settings_module', {})),
                    json.dumps(permission_data.get('essential_setting_module', {})),
                    json.dumps(permission_data.get('project_setting_module', {})),
                    json.dumps(permission_data.get('product_module', {})),
                    json.dumps(permission_data.get('company_module', {})),
                    json.dumps(permission_data.get('party_module', {})),
                    json.dumps(permission_data.get('booking_module', {})),
                    json.dumps(permission_data.get('loan_module', {})),
                    json.dumps(permission_data.get('pallot_module', {})),
                    json.dumps(permission_data.get('delivery_module', {})),
                    json.dumps(permission_data.get('ledger_module', {})),
                    json.dumps(permission_data.get('hr_module', {})),
                    json.dumps(permission_data.get('accounts_module', {})),
                    json.dumps(permission_data.get('inventory_module', {})),
                    json.dumps(permission_data.get('sr_module', {})),
                    json.dumps(permission_data.get('account_setting_module', {})),
                    json.dumps(permission_data.get('bank_setting_module', {})),
                    permission_data.get('created_at'),
                    permission_data.get('updated_at'),
                    permission_data.get('created_by'),
                    permission_data.get('updated_by'),
                    permission_data.get('is_deleted', False),
                    permission_data.get('deleted_at'),
                    permission_data.get('deleted_by'),
                    permission_data.get('_key'),
                    datetime.now(),
                    permission_data.get('id'),
                    existing['id']
                ))
            else:
                cursor.execute("""
                    INSERT INTO user_permissions (
                        user_id, role_id, companies, business_types, factories,
                        user_module, settings_module, essential_setting_module, project_setting_module,
                        product_module, company_module, party_module, booking_module, loan_module,
                        pallot_module, delivery_module, ledger_module, hr_module, accounts_module,
                        inventory_module, sr_module, account_setting_module, bank_setting_module,
                        created_at, updated_at, created_by, updated_by, is_deleted,
                        deleted_at, deleted_by, _key, last_sync, server_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    permission_data.get('user'),
                    permission_data.get('role'),
                    json.dumps(permission_data.get('companies', [])),
                    json.dumps(permission_data.get('business_types', {})),
                    json.dumps(permission_data.get('factories', {})),
                    json.dumps(permission_data.get('user_module', {})),
                    json.dumps(permission_data.get('settings_module', {})),
                    json.dumps(permission_data.get('essential_setting_module', {})),
                    json.dumps(permission_data.get('project_setting_module', {})),
                    json.dumps(permission_data.get('product_module', {})),
                    json.dumps(permission_data.get('company_module', {})),
                    json.dumps(permission_data.get('party_module', {})),
                    json.dumps(permission_data.get('booking_module', {})),
                    json.dumps(permission_data.get('loan_module', {})),
                    json.dumps(permission_data.get('pallot_module', {})),
                    json.dumps(permission_data.get('delivery_module', {})),
                    json.dumps(permission_data.get('ledger_module', {})),
                    json.dumps(permission_data.get('hr_module', {})),
                    json.dumps(permission_data.get('accounts_module', {})),
                    json.dumps(permission_data.get('inventory_module', {})),
                    json.dumps(permission_data.get('sr_module', {})),
                    json.dumps(permission_data.get('account_setting_module', {})),
                    json.dumps(permission_data.get('bank_setting_module', {})),
                    permission_data.get('created_at'),
                    permission_data.get('updated_at'),
                    permission_data.get('created_by'),
                    permission_data.get('updated_by'),
                    permission_data.get('is_deleted', False),
                    permission_data.get('deleted_at'),
                    permission_data.get('deleted_by'),
                    permission_data.get('_key'),
                    datetime.now(),
                    permission_data.get('id')
                ))
            
            perm_id = cursor.fetchone()['id']
            conn.commit()
            return perm_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving permissions: {e}")
            return None
        finally:
            cursor.close()
    
    def save_user_settings(self, settings_data: Dict[str, Any]) -> Optional[int]:
        """Save or update user settings"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id FROM user_setting 
                WHERE server_id = %s OR user_id = %s
                LIMIT 1
            """, (settings_data.get('id'), settings_data.get('user')))
            
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute("""
                    UPDATE user_setting SET
                        user_id = %s,
                        item_per_page = %s,
                        theme = %s,
                        lang = %s,
                        created_at = %s,
                        updated_at = %s,
                        created_by = %s,
                        updated_by = %s,
                        is_deleted = %s,
                        deleted_at = %s,
                        deleted_by = %s,
                        _key = %s,
                        last_sync = %s,
                        server_id = %s
                    WHERE id = %s
                    RETURNING id
                """, (
                    settings_data.get('user'),
                    settings_data.get('item_per_page', 50),
                    settings_data.get('theme', 'full'),
                    settings_data.get('lang', 'en'),
                    settings_data.get('created_at'),
                    settings_data.get('updated_at'),
                    settings_data.get('created_by'),
                    settings_data.get('updated_by'),
                    settings_data.get('is_deleted', False),
                    settings_data.get('deleted_at'),
                    settings_data.get('deleted_by'),
                    settings_data.get('_key'),
                    datetime.now(),
                    settings_data.get('id'),
                    existing['id']
                ))
            else:
                cursor.execute("""
                    INSERT INTO user_setting (
                        user_id, item_per_page, theme, lang,
                        created_at, updated_at, created_by, updated_by,
                        is_deleted, deleted_at, deleted_by, _key, last_sync, server_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    settings_data.get('user'),
                    settings_data.get('item_per_page', 50),
                    settings_data.get('theme', 'full'),
                    settings_data.get('lang', 'en'),
                    settings_data.get('created_at'),
                    settings_data.get('updated_at'),
                    settings_data.get('created_by'),
                    settings_data.get('updated_by'),
                    settings_data.get('is_deleted', False),
                    settings_data.get('deleted_at'),
                    settings_data.get('deleted_by'),
                    settings_data.get('_key'),
                    datetime.now(),
                    settings_data.get('id')
                ))
            
            setting_id = cursor.fetchone()['id']
            conn.commit()
            return setting_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving settings: {e}")
            return None
        finally:
            cursor.close()
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email from local database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT u.*, r.name as role_name,
                       p.companies, p.user_module, p.settings_module,
                       s.item_per_page, s.theme, s.lang
                FROM "user" u
                LEFT JOIN users_role r ON u.role_id = r.id
                LEFT JOIN user_permissions p ON u.id = p.user_id
                LEFT JOIN user_setting s ON u.id = s.user_id
                WHERE u.email = %s 
                AND u.is_active = TRUE 
                AND u.is_deleted = FALSE
                LIMIT 1
            """, (email,))
            
            user = cursor.fetchone()
            
            if user:
                # Convert to dict and parse JSON fields
                user_dict = dict(user)
                
                if user_dict.get('companies'):
                    user_dict['companies'] = json.loads(user_dict['companies'])
                if user_dict.get('user_module'):
                    user_dict['user_module'] = json.loads(user_dict['user_module'])
                if user_dict.get('settings_module'):
                    user_dict['settings_module'] = json.loads(user_dict['settings_module'])
                
                return user_dict
            return None
            
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
        finally:
            cursor.close()
    
    def verify_credentials(self, email: str, password: str) -> bool:
        """Verify credentials against local database"""
        from passlib.hash import django_pbkdf2_sha256
        
        user = self.get_user_by_email(email)
        if not user:
            return False
        
        # Verify password using Django's hashing algorithm
        try:
            if django_pbkdf2_sha256.verify(password, user['password']):
                return True
        except Exception as e:
            logger.error(f"Password verification error: {e}")
        
        return False
    
    def update_last_login(self, email: str):
        """Update user's last login time"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE "user" 
                SET last_login = %s, is_logged_in = TRUE 
                WHERE email = %s
            """, (datetime.now(), email))
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating last login: {e}")
        finally:
            cursor.close()
    
    def logout_user(self, email: str):
        """Logout user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE "user" 
                SET is_logged_in = FALSE 
                WHERE email = %s
            """, (email,))
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Error logging out user: {e}")
        finally:
            cursor.close()
    
    def get_app_config(self, key: str) -> Optional[str]:
        """Get app configuration value"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT value FROM app_config WHERE key = %s
            """, (key,))
            
            result = cursor.fetchone()
            return result['value'] if result else None
        except Exception as e:
            logger.error(f"Error getting app config: {e}")
            return None
        finally:
            cursor.close()
    
    def set_app_config(self, key: str, value: str):
        """Set app configuration value"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO app_config (key, value, updated_at)
                VALUES (%s, %s, %s)
                ON CONFLICT (key) DO UPDATE SET
                value = EXCLUDED.value,
                updated_at = EXCLUDED.updated_at
            """, (key, value, datetime.now()))
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Error setting app config: {e}")
        finally:
            cursor.close()

# Global instance
db_handler = PostgreyHandler()