"""
Database migration script to create new tables for payment, orders, and analytics
Run this after updating models_db.py to create the new tables in the database
"""

from database import engine, Base
from models_db import (
    Transaction, AccountBalance, Order, OrderItem,
    HealthGoal, NutritionLog
)

def create_new_tables():
    """Create all new tables defined in models_db.py"""
    print("Creating new tables...")
    
    # Import all models to ensure they're registered with Base
    from models_db import (
        User, UserDietaryPreference, UserAllergy, UserFavoriteCuisine,
        UserDislikedIngredient, FoodItem, FoodDietaryTag, FoodIngredient,
        FoodNutrition, UserInteraction, Restaurant, AnalysisCache,
        Transaction, AccountBalance, Order, OrderItem, HealthGoal, NutritionLog
    )
    
    # Create all tables (will only create ones that don't exist)
    Base.metadata.create_all(bind=engine)
    
    print("✓ New tables created successfully!")
    print("  - transactions")
    print("  - account_balances")
    print("  - orders")
    print("  - order_items")
    print("  - health_goals")
    print("  - nutrition_logs")

if __name__ == "__main__":
    create_new_tables()
