"""
Simple database migration for onboarding tables
"""
import sys
import os

# Add parent directory to path so we can import database module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from database import init_db
    print("Running database initialization...")
    init_db()
    print("✓ All tables created/updated successfully!")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
