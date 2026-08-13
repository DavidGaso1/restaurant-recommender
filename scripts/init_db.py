#!/usr/bin/env python
"""
Database initialization and seed script
Run this to set up the database and populate with sample data
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment variables
load_dotenv()

from database import init_db, SessionLocal
from repositories import UserRepository, FoodItemRepository, UserInteractionRepository
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_users(db, users_data: list):
    """Load users into database"""
    logger.info("🔄 Seeding users...")
    for user_data in users_data:
        user = UserRepository.create_user(
            db=db,
            user_id=user_data["user_id"],
            name=user_data["name"]
        )
        
        # Add dietary preferences
        for pref in user_data.get("dietary_preferences", []):
            UserRepository.add_dietary_preference(db, user.user_id, pref)
        
        # Add allergies
        for allergy in user_data.get("allergies", []):
            UserRepository.add_allergy(db, user.user_id, allergy)
        
        # Add favorite cuisines
        for cuisine in user_data.get("favorite_cuisines", []):
            UserRepository.add_favorite_cuisine(db, user.user_id, cuisine)
        
        # Add disliked ingredients
        for ingredient in user_data.get("disliked_ingredients", []):
            UserRepository.add_disliked_ingredient(db, user.user_id, ingredient)
    
    logger.info(f"✓ Seeded {len(users_data)} users")


def seed_food_items(db, restaurants_data: list):
    """Load food items into database"""
    logger.info("🔄 Seeding food items...")
    count = 0
    
    for restaurant_data in restaurants_data:
        for item_data in restaurant_data.get("items", []):
            food = FoodItemRepository.create_food_item(
                db=db,
                item_id=item_data["item_id"],
                name=item_data["name"],
                restaurant=restaurant_data["restaurant"],
                cuisine=restaurant_data["cuisine"],
                category=item_data.get("category", "General"),
                description=item_data.get("description")
            )
            
            # Add dietary tags
            for tag in item_data.get("dietary_tags", []):
                FoodItemRepository.add_dietary_tag(db, food.item_id, tag)
            
            # Add ingredients
            for ingredient in item_data.get("ingredients", []):
                FoodItemRepository.add_ingredient(db, food.item_id, ingredient)
            
            # Add nutrition info if available
            if "nutrition" in item_data:
                nutrition = item_data["nutrition"]
                FoodItemRepository.add_nutrition(
                    db=db,
                    item_id=food.item_id,
                    calories=nutrition.get("calories", 0),
                    protein=nutrition.get("protein", 0),
                    carbs=nutrition.get("carbs", 0),
                    fat=nutrition.get("fat", 0),
                    fiber=nutrition.get("fiber"),
                    sugar=nutrition.get("sugar"),
                    sodium=nutrition.get("sodium")
                )
            
            count += 1
    
    logger.info(f"✓ Seeded {count} food items")


def seed_interactions(db, interactions_data: list):
    """Load user interactions into database"""
    logger.info("🔄 Seeding user interactions...")
    
    for interaction in interactions_data:
        UserInteractionRepository.rate_food_item(
            db=db,
            user_id=interaction["user_id"],
            item_id=interaction["item_id"],
            rating=interaction["rating"],
            review=interaction.get("review")
        )
    
    logger.info(f"✓ Seeded {len(interactions_data)} interactions")


def load_sample_data():
    """Load sample data from JSON files"""
    data_dir = Path(__file__).parent.parent / "data"
    
    # Load users
    with open(data_dir / "sample_users.json") as f:
        users = json.load(f)
    
    # Load restaurants (food items)
    with open(data_dir / "sample_restaurants.json") as f:
        restaurants = json.load(f)
    
    # Load interactions
    with open(data_dir / "sample_interactions.json") as f:
        interactions = json.load(f)
    
    return users, restaurants, interactions


def main():
    """Main initialization function"""
    try:
        logger.info("=" * 50)
        logger.info("DATABASE INITIALIZATION")
        logger.info("=" * 50)
        
        # Step 1: Create tables
        logger.info("\n📋 Creating database tables...")
        init_db()
        
        # Step 2: Get database session
        db = SessionLocal()
        
        # Step 3: Load and seed data
        logger.info("\n📊 Loading sample data...")
        users, restaurants, interactions = load_sample_data()
        
        logger.info("\n📝 Populating database...")
        seed_users(db, users)
        seed_food_items(db, restaurants)
        seed_interactions(db, interactions)
        
        db.close()
        
        logger.info("\n" + "=" * 50)
        logger.info("✅ DATABASE INITIALIZATION COMPLETE")
        logger.info("=" * 50)
        logger.info("\nNext steps:")
        logger.info("1. Start the API: python -m uvicorn api:app --reload")
        logger.info("2. Visit API docs: http://localhost:8000/api/docs")
        logger.info("3. Start the frontend: cd frontend && npm run dev")
        
    except Exception as e:
        logger.error(f"❌ Initialization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
