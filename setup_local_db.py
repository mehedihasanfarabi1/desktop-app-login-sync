# setup_local_db.py
import psycopg2
from app.config import LOCAL_DB_CONFIG

def create_database_if_not_exists():
    """Create database if it doesn't exist"""
    # Connect to default postgres database
    conn = psycopg2.connect(
        host=LOCAL_DB_CONFIG["host"],
        port=LOCAL_DB_CONFIG["port"],
        database="postgres",
        user=LOCAL_DB_CONFIG["user"],
        password=LOCAL_DB_CONFIG["password"]
    )
    
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{LOCAL_DB_CONFIG['database']}'")
    
    if not cursor.fetchone():
        print(f"Creating database '{LOCAL_DB_CONFIG['database']}'...")
        cursor.execute(f"CREATE DATABASE {LOCAL_DB_CONFIG['database']}")
        print("Database created successfully!")
    else:
        print(f"Database '{LOCAL_DB_CONFIG['database']}' already exists.")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    create_database_if_not_exists()