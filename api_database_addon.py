"""
Database-backed API routes for the restaurant recommendation system
Add these imports and routes to api.py to enable database features

Integration Instructions:
1. Add these imports after existing imports in api.py
2. Add the app startup event
3. Add these routes to your FastAPI app
"""

# Add these imports to the top of api.py:
"""
from sqlalchemy.orm import Session
from database import get_db, init_db
from repositories import (
    UserRepository, FoodItemRepository, UserInteractionRepository,
    AnalysisCacheRepository
)
from models_db import User as DBUser, FoodItem as DBFoodItem
import hashlib
from datetime import datetime, timedelta
"""

# ==================== Startup Event ====================

# Add this before app.get/post decorators:
"""
@app.on_event("startup")
async def startup_event():
    \"\"\"Initialize database on application startup\"\"\"
    try:
        init_db()
        logger.info("✓ Database initialized successfully")
    except Exception as e:
        logger.warning(f"Database initialization: {e}")
"""


# ==================== DATABASE USER ENDPOINTS ====================

async def db_create_user(name: str, email: Optional[str], db: Session):
    """Create a new user in database"""
    import uuid
    user_id = f"user_{uuid.uuid4().hex[:8]}"
    user = UserRepository.create_user(db, user_id, name, email)
    return {
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }


async def db_get_user_profile(user_id: str, db: Session):
    """Get user profile from database"""
    user = UserRepository.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    return {
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "dietary_preferences": [p.preference for p in user.dietary_preferences],
        "allergies": [a.allergy for a in user.allergies],
        "favorite_cuisines": [c.cuisine for c in user.favorite_cuisines],
        "disliked_ingredients": [i.ingredient for i in user.disliked_ingredients],
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat()
    }


async def db_get_user_ratings(user_id: str, db: Session):
    """Get all ratings from a user"""
    interactions = UserInteractionRepository.get_user_ratings(db, user_id)
    return {
        "user_id": user_id,
        "ratings": [
            {
                "item_id": i.item_id,
                "rating": i.rating,
                "review": i.review,
                "created_at": i.created_at.isoformat()
            }
            for i in interactions
        ],
        "total": len(interactions)
    }


# ==================== DATABASE FOOD ITEM ENDPOINTS ====================

async def db_create_food_item(name: str, restaurant: str, cuisine: str, 
                              category: str, db: Session):
    """Create a new food item in database"""
    import uuid
    item_id = f"food_{uuid.uuid4().hex[:8]}"
    food = FoodItemRepository.create_food_item(
        db, item_id, name, restaurant, cuisine, category
    )
    return {
        "item_id": food.item_id,
        "name": food.name,
        "restaurant": food.restaurant,
        "cuisine": food.cuisine,
        "category": food.category,
        "created_at": food.created_at.isoformat()
    }


async def db_get_food_item_details(item_id: str, db: Session):
    """Get detailed food item info from database"""
    food = FoodItemRepository.get_food_item(db, item_id)
    if not food:
        raise HTTPException(status_code=404, detail=f"Food item {item_id} not found")
    
    response = {
        "item_id": food.item_id,
        "name": food.name,
        "restaurant": food.restaurant,
        "cuisine": food.cuisine,
        "category": food.category,
        "description": food.description,
        "dietary_tags": [t.tag for t in food.dietary_tags],
        "ingredients": [i.ingredient for i in food.ingredients],
        "created_at": food.created_at.isoformat()
    }
    
    if food.nutrition:
        response["nutrition"] = {
            "calories": food.nutrition.calories,
            "protein": food.nutrition.protein,
            "carbs": food.nutrition.carbs,
            "fat": food.nutrition.fat,
            "fiber": food.nutrition.fiber,
            "sugar": food.nutrition.sugar,
            "sodium": food.nutrition.sodium
        }
    
    return response


async def db_search_food_items(db: Session, cuisine: Optional[str] = None,
                               restaurant: Optional[str] = None,
                               dietary_tag: Optional[str] = None):
    """Search food items in database"""
    items = FoodItemRepository.get_all_food_items(db)
    
    # Apply filters
    if cuisine:
        items = [i for i in items if i.cuisine.lower() == cuisine.lower()]
    if restaurant:
        items = [i for i in items if i.restaurant.lower() == restaurant.lower()]
    
    results = []
    for item in items:
        # Check dietary tag filter
        if dietary_tag:
            tags = [t.tag for t in item.dietary_tags]
            if dietary_tag not in tags:
                continue
        
        results.append({
            "item_id": item.item_id,
            "name": item.name,
            "restaurant": item.restaurant,
            "cuisine": item.cuisine,
            "category": item.category,
            "dietary_tags": [t.tag for t in item.dietary_tags]
        })
    
    return {
        "results": results,
        "total": len(results)
    }


# ==================== DATABASE RATING/INTERACTION ENDPOINTS ====================

async def db_rate_food_item(user_id: str, item_id: str, rating: int,
                            review: Optional[str], db: Session):
    """Rate a food item in database"""
    # Verify user and item exist
    user = UserRepository.get_user(db, user_id)
    food = FoodItemRepository.get_food_item(db, item_id)
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    if not food:
        raise HTTPException(status_code=404, detail=f"Food item {item_id} not found")
    
    interaction = UserInteractionRepository.rate_food_item(
        db, user_id, item_id, rating, review
    )
    
    return {
        "user_id": interaction.user_id,
        "item_id": interaction.item_id,
        "rating": interaction.rating,
        "review": interaction.review,
        "created_at": interaction.created_at.isoformat()
    }


async def db_get_food_item_ratings(item_id: str, db: Session):
    """Get all ratings for a food item"""
    interactions = UserInteractionRepository.get_item_ratings(db, item_id)
    
    if not interactions:
        ratings = []
        average = 0
    else:
        ratings = [
            {
                "user_id": i.user_id,
                "rating": i.rating,
                "review": i.review
            }
            for i in interactions
        ]
        average = sum(i.rating for i in interactions) / len(interactions)
    
    return {
        "item_id": item_id,
        "ratings": ratings,
        "total_ratings": len(ratings),
        "average_rating": round(average, 2)
    }


# ==================== CACHE ENDPOINTS ====================

async def db_cache_analysis(food_name: str, analysis_data: dict, 
                            expires_hours: int, db: Session):
    """Cache AI analysis result to reduce API calls"""
    food_hash = hashlib.sha256(food_name.encode()).hexdigest()
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    
    AnalysisCacheRepository.cache_analysis(
        db, food_hash, food_name, analysis_data, expires_at
    )
    
    return {
        "food_name": food_name,
        "cached": True,
        "expires_at": expires_at.isoformat()
    }


async def db_get_cached_analysis(food_name: str, db: Session):
    """Get cached analysis if available"""
    food_hash = hashlib.sha256(food_name.encode()).hexdigest()
    cache = AnalysisCacheRepository.get_cached_analysis(db, food_hash)
    
    if not cache:
        return {"found": False}
    
    return {
        "found": True,
        "food_name": cache.food_name,
        "analysis": cache.analysis_result,
        "created_at": cache.created_at.isoformat()
    }


 



# Add these routes to api.py after existing routes:

