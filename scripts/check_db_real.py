import os
import sys
from sqlalchemy import create_engine, inspect, text

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config.config import DATABASE_URL
except ImportError:
    # Fallback if config import fails
    DATABASE_URL = "postgresql://REC:Shield2020@127.0.0.1/restaurant_recommendation"

def check_database():
    print(f"Checking database at {DATABASE_URL}...")
    try:
        engine = create_engine(DATABASE_URL)
        inspector = inspect(engine)
        
        tables = inspector.get_table_names()
        print(f"Found {len(tables)} tables: {', '.join(tables)}")
        
        with engine.connect() as conn:
            for table in tables:
                try:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    print(f"- {table}: {count} rows")
                except Exception as e:
                    print(f"- {table}: Error counting rows ({e})")
                    
        print("\nDatabase check complete.")
        return True
    except Exception as e:
        print(f"Database check failed: {e}")
        return False

if __name__ == "__main__":
    check_database()
