import os
import sys
from pathlib import Path
from sqlalchemy import text

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import engine

def migrate():
    print("Migrating database...")
    with engine.connect() as conn:
        try:
            # Check if column exists (SQLite compatible)
            # Try to select the column, if it fails, it doesn't exist
            try:
                conn.execute(text("SELECT phone FROM users LIMIT 1"))
                print("Column 'phone' already exists.")
            except Exception:
                print("Adding column 'phone' to table 'users'...")
                conn.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
                conn.commit()
                print("Migration successful!")
        except Exception as e:
            print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
