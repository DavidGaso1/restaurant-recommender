#!/usr/bin/env python
"""
Database integration tests
Verify that all database operations work correctly
"""

import os
import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from database import SessionLocal, init_db
from repositories import (
    UserRepository, FoodItemRepository, UserInteractionRepository,
    AnalysisCacheRepository
)
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def test_database_connection():
    """Test basic database connection"""
    logger.info("\n🧪 Testing database connection...")
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        logger.info("✓ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        return False


def test_user_operations():
    """Test user CRUD operations"""
    logger.info("\n🧪 Testing user operations...")
    db = SessionLocal()
    user = None
    
    try:
        # Create user
        user = UserRepository.create_user(db, "test_user_001", "Test User", "test@example.com")
        logger.info(f"✓ Created user: {user.user_id}")
        
        # Add dietary preference
        pref = UserRepository.add_dietary_preference(db, user.user_id, "vegetarian")
        logger.info(f"✓ Added dietary preference: vegetarian")
        
        # Add allergy
        allergy = UserRepository.add_allergy(db, user.user_id, "nuts")
        logger.info(f"✓ Added allergy: nuts")
        
        # Add favorite cuisine
        cuisine = UserRepository.add_favorite_cuisine(db, user.user_id, "Italian")
        logger.info(f"✓ Added favorite cuisine: Italian")
        
        # Retrieve user
        retrieved = UserRepository.get_user(db, user.user_id)
        assert retrieved is not None, "Failed to retrieve user"
        assert len(retrieved.dietary_preferences) == 1, "Dietary preferences not saved"
        assert len(retrieved.allergies) == 1, "Allergies not saved"
        assert len(retrieved.favorite_cuisines) == 1, "Cuisines not saved"
        logger.info(f"✓ Retrieved user with all relationships")
        
        # Update user
        updated = UserRepository.update_user(db, user.user_id, name="Updated Test User")
        assert updated.name == "Updated Test User", "User update failed"
        logger.info(f"✓ Updated user name")
        
        return True
    except Exception as e:
        logger.error(f"✗ User operations failed: {e}")
        return False
    finally:
        # Cleanup
        if user:
            UserRepository.delete_user(db, user.user_id)
        db.close()


def test_food_item_operations():
    """Test food item CRUD operations"""
    logger.info("\n🧪 Testing food item operations...")
    db = SessionLocal()
    food = None
    
    try:
        # Create food item
        food = FoodItemRepository.create_food_item(
            db, "test_food_001", "Test Pizza", "Test Restaurant",
            "Italian", "Pizza", "A delicious test pizza"
        )
        logger.info(f"✓ Created food item: {food.item_id}")
        
        # Add dietary tag
        tag = FoodItemRepository.add_dietary_tag(db, food.item_id, "vegetarian")
        logger.info(f"✓ Added dietary tag: vegetarian")
        
        # Add ingredient
        ingredient = FoodItemRepository.add_ingredient(db, food.item_id, "tomato")
        logger.info(f"✓ Added ingredient: tomato")
        
        # Add nutrition info
        nutrition = FoodItemRepository.add_nutrition(
            db, food.item_id,
            calories=250, protein=12, carbs=35, fat=8,
            fiber=2, sugar=5, sodium=600
        )
        logger.info(f"✓ Added nutrition info: 250 cal, 12g protein")
        
        # Retrieve food item
        retrieved = FoodItemRepository.get_food_item(db, food.item_id)
        assert retrieved is not None, "Failed to retrieve food item"
        assert len(retrieved.dietary_tags) == 1, "Dietary tags not saved"
        assert len(retrieved.ingredients) == 1, "Ingredients not saved"
        assert retrieved.nutrition is not None, "Nutrition not saved"
        assert retrieved.nutrition.calories == 250, "Nutrition values incorrect"
        logger.info(f"✓ Retrieved food item with all relationships")
        
        # Search by cuisine
        items = FoodItemRepository.get_by_cuisine(db, "Italian")
        assert len(items) > 0, "Failed to search by cuisine"
        logger.info(f"✓ Found {len(items)} Italian items")
        
        return True
    except Exception as e:
        logger.error(f"✗ Food item operations failed: {e}")
        return False
    finally:
        # Cleanup
        if food:
            FoodItemRepository.delete_food_item(db, food.item_id)
        db.close()


def test_interaction_operations():
    """Test user interaction CRUD operations"""
    logger.info("\n🧪 Testing interaction operations...")
    db = SessionLocal()
    user = None
    food = None
    
    try:
        # Create test user and food item
        user = UserRepository.create_user(db, "test_user_inter", "Test User", None)
        food = FoodItemRepository.create_food_item(
            db, "test_food_inter", "Test Item", "Test Restaurant",
            "Italian", "Pasta"
        )
        logger.info(f"✓ Created test user and food item")
        
        # Rate food item
        rating = UserInteractionRepository.rate_food_item(
            db, user.user_id, food.item_id, 5, "Excellent!"
        )
        assert rating.rating == 5, "Rating not saved correctly"
        logger.info(f"✓ Created rating: 5 stars")
        
        # Get user ratings
        user_ratings = UserInteractionRepository.get_user_ratings(db, user.user_id)
        assert len(user_ratings) == 1, "Failed to retrieve user ratings"
        logger.info(f"✓ Retrieved user ratings: {len(user_ratings)} rating(s)")
        
        # Get item ratings
        item_ratings = UserInteractionRepository.get_item_ratings(db, food.item_id)
        assert len(item_ratings) == 1, "Failed to retrieve item ratings"
        logger.info(f"✓ Retrieved item ratings: {len(item_ratings)} rating(s)")
        
        # Update rating
        updated = UserInteractionRepository.rate_food_item(
            db, user.user_id, food.item_id, 4, "Very good"
        )
        assert updated.rating == 4, "Rating update failed"
        logger.info(f"✓ Updated rating: 4 stars")
        
        # Delete rating
        deleted = UserInteractionRepository.delete_rating(db, user.user_id, food.item_id)
        assert deleted, "Failed to delete rating"
        logger.info(f"✓ Deleted rating")
        
        return True
    except Exception as e:
        logger.error(f"✗ Interaction operations failed: {e}")
        return False
    finally:
        # Cleanup
        if user:
            UserRepository.delete_user(db, user.user_id)
        if food:
            FoodItemRepository.delete_food_item(db, food.item_id)
        db.close()


def test_cache_operations():
    """Test analysis cache operations"""
    logger.info("\n🧪 Testing cache operations...")
    db = SessionLocal()
    
    try:
        import hashlib
        from datetime import datetime, timedelta, timezone
        
        # Cache analysis
        food_name = "Test Pizza"
        food_hash = hashlib.sha256(food_name.encode()).hexdigest()
        analysis = {
            "health_score": 7,
            "benefits": ["Good source of carbs"],
            "considerations": ["High in sodium"]
        }
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
        
        cache = AnalysisCacheRepository.cache_analysis(
            db, food_hash, food_name, analysis, expires_at
        )
        logger.info(f"✓ Cached analysis for: {food_name}")
        
        # Retrieve cached analysis
        retrieved = AnalysisCacheRepository.get_cached_analysis(db, food_hash)
        assert retrieved is not None, "Failed to retrieve cached analysis"
        assert retrieved.analysis_result == analysis, "Cached data mismatch"
        logger.info(f"✓ Retrieved cached analysis: {retrieved.food_name}")
        
        # Test expired cache
        expired_cache = AnalysisCacheRepository.cache_analysis(
            db, "expired_hash", "Expired Food",
            {"score": 5}, datetime.now(timezone.utc) - timedelta(hours=1)
        )
        expired_result = AnalysisCacheRepository.get_cached_analysis(db, "expired_hash")
        assert expired_result is None, "Expired cache should not be returned"
        logger.info(f"✓ Expired cache correctly removed")
        
        return True
    except Exception as e:
        logger.error(f"✗ Cache operations failed: {e}")
        return False
    finally:
        db.close()


def run_all_tests():
    """Run all database tests"""
    logger.info("=" * 50)
    logger.info("DATABASE INTEGRATION TESTS")
    logger.info("=" * 50)
    
    results = []
    
    # Initialize database
    try:
        init_db()
        logger.info("✓ Database tables initialized")
    except Exception as e:
        logger.warning(f"Database tables may already exist: {e}")
    
    # Run tests
    results.append(("Connection", test_database_connection()))
    results.append(("User Operations", test_user_operations()))
    results.append(("Food Item Operations", test_food_item_operations()))
    results.append(("Interaction Operations", test_interaction_operations()))
    results.append(("Cache Operations", test_cache_operations()))
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("TEST SUMMARY")
    logger.info("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        logger.info(f"{test_name:.<40} {status}")
    
    logger.info("=" * 50)
    logger.info(f"Total: {passed}/{total} tests passed")
    logger.info("=" * 50)
    
    if passed == total:
        logger.info("\n✅ All tests passed! Database integration is working correctly.")
        return True
    else:
        logger.error(f"\n❌ {total - passed} test(s) failed. Check the errors above.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
