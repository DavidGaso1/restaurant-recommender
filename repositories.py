"""
Database repository/DAO layer for clean separation of concerns
Provides methods for database CRUD operations
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from typing import List, Optional
import logging

from models_db import (
    User, UserDietaryPreference, UserAllergy, UserFavoriteCuisine,
    UserDislikedIngredient, FoodItem, FoodDietaryTag, FoodIngredient,
    FoodNutrition, UserInteraction, Restaurant, AnalysisCache
)

logger = logging.getLogger(__name__)


# ==================== USER OPERATIONS ====================

class UserRepository:
    """Repository for user-related database operations"""

    @staticmethod
    def create_user(db: Session, user_id: str, name: str, email: Optional[str] = None, phone: Optional[str] = None, password_hash: Optional[str] = None) -> User:
        """Create a new user"""
        user = User(user_id=user_id, name=name, email=email, phone=phone, password_hash=password_hash)
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"Created user: {user_id}")
        return user

    @staticmethod
    def get_user(db: Session, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.user_id == user_id).first()

    @staticmethod
    def get_all_users(db: Session, limit: int = 100) -> List[User]:
        """Get all users with optional limit"""
        return db.query(User).limit(limit).all()

    @staticmethod
    def update_user(db: Session, user_id: str, name: Optional[str] = None,
                    email: Optional[str] = None, phone: Optional[str] = None) -> Optional[User]:
        """Update user information"""
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return None
        if name:
            user.name = name
        if email:
            user.email = email
        if phone:
            user.phone = phone
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        logger.info(f"Updated user: {user_id}")
        return user

    @staticmethod
    def delete_user(db: Session, user_id: str) -> bool:
        """Delete user and all related data"""
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return False
        db.delete(user)
        db.commit()
        logger.info(f"Deleted user: {user_id}")
        return True

    @staticmethod
    def add_dietary_preference(db: Session, user_id: str, preference: str) -> UserDietaryPreference:
        """Add a dietary preference to user"""
        pref = UserDietaryPreference(user_id=user_id, preference=preference)
        db.add(pref)
        db.commit()
        db.refresh(pref)
        return pref

    @staticmethod
    def add_allergy(db: Session, user_id: str, allergy: str) -> UserAllergy:
        """Add an allergy to user"""
        allergy_obj = UserAllergy(user_id=user_id, allergy=allergy)
        db.add(allergy_obj)
        db.commit()
        db.refresh(allergy_obj)
        return allergy_obj

    @staticmethod
    def add_favorite_cuisine(db: Session, user_id: str, cuisine: str) -> UserFavoriteCuisine:
        """Add a favorite cuisine to user"""
        cuisine_obj = UserFavoriteCuisine(user_id=user_id, cuisine=cuisine)
        db.add(cuisine_obj)
        db.commit()
        db.refresh(cuisine_obj)
        return cuisine_obj

    @staticmethod
    def add_disliked_ingredient(db: Session, user_id: str, ingredient: str) -> UserDislikedIngredient:
        """Add a disliked ingredient to user"""
        ingredient_obj = UserDislikedIngredient(user_id=user_id, ingredient=ingredient)
        db.add(ingredient_obj)
        db.commit()
        db.refresh(ingredient_obj)
        return ingredient_obj


# ==================== FOOD ITEM OPERATIONS ====================

class FoodItemRepository:
    """Repository for food item related database operations"""

    @staticmethod
    def create_food_item(db: Session, item_id: str, name: str, restaurant: str,
                        cuisine: str, category: str, description: Optional[str] = None) -> FoodItem:
        """Create a new food item"""
        food = FoodItem(
            item_id=item_id,
            name=name,
            restaurant=restaurant,
            cuisine=cuisine,
            category=category,
            description=description
        )
        db.add(food)
        db.commit()
        db.refresh(food)
        logger.info(f"Created food item: {item_id}")
        return food

    @staticmethod
    def get_food_item(db: Session, item_id: str) -> Optional[FoodItem]:
        """Get food item by ID"""
        return db.query(FoodItem).filter(FoodItem.item_id == item_id).first()

    @staticmethod
    def get_all_food_items(db: Session, limit: int = 100) -> List[FoodItem]:
        """Get all food items"""
        return db.query(FoodItem).limit(limit).all()

    @staticmethod
    def get_by_restaurant(db: Session, restaurant: str) -> List[FoodItem]:
        """Get all food items from a specific restaurant"""
        return db.query(FoodItem).filter(FoodItem.restaurant == restaurant).all()

    @staticmethod
    def get_by_cuisine(db: Session, cuisine: str) -> List[FoodItem]:
        """Get all food items of a specific cuisine"""
        return db.query(FoodItem).filter(FoodItem.cuisine == cuisine).all()

    @staticmethod
    def delete_food_item(db: Session, item_id: str) -> bool:
        """Delete food item"""
        food = db.query(FoodItem).filter(FoodItem.item_id == item_id).first()
        if not food:
            return False
        db.delete(food)
        db.commit()
        logger.info(f"Deleted food item: {item_id}")
        return True

    @staticmethod
    def add_dietary_tag(db: Session, item_id: str, tag: str) -> FoodDietaryTag:
        """Add dietary tag to food item"""
        tag_obj = FoodDietaryTag(item_id=item_id, tag=tag)
        db.add(tag_obj)
        db.commit()
        db.refresh(tag_obj)
        return tag_obj

    @staticmethod
    def add_ingredient(db: Session, item_id: str, ingredient: str) -> FoodIngredient:
        """Add ingredient to food item"""
        ingredient_obj = FoodIngredient(item_id=item_id, ingredient=ingredient)
        db.add(ingredient_obj)
        db.commit()
        db.refresh(ingredient_obj)
        return ingredient_obj

    @staticmethod
    def add_nutrition(db: Session, item_id: str, calories: float, protein: float,
                     carbs: float, fat: float, fiber: Optional[float] = None,
                     sugar: Optional[float] = None, sodium: Optional[float] = None) -> FoodNutrition:
        """Add nutrition information to food item"""
        nutrition = FoodNutrition(
            item_id=item_id,
            calories=calories,
            protein=protein,
            carbs=carbs,
            fat=fat,
            fiber=fiber,
            sugar=sugar,
            sodium=sodium
        )
        db.add(nutrition)
        db.commit()
        db.refresh(nutrition)
        return nutrition


# ==================== USER INTERACTION OPERATIONS ====================

class UserInteractionRepository:
    """Repository for user interactions (ratings/reviews)"""

    @staticmethod
    def rate_food_item(db: Session, user_id: str, item_id: str, rating: int,
                      review: Optional[str] = None) -> UserInteraction:
        """Create or update a rating for a food item"""
        # Check if rating already exists
        existing = db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.item_id == item_id
        ).first()

        if existing:
            existing.rating = rating
            existing.review = review
            existing.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(existing)
            logger.info(f"Updated rating: {user_id} → {item_id}")
            return existing
        else:
            interaction = UserInteraction(
                user_id=user_id,
                item_id=item_id,
                rating=rating,
                review=review
            )
            db.add(interaction)
            db.commit()
            db.refresh(interaction)
            logger.info(f"Created rating: {user_id} → {item_id}")
            return interaction

    @staticmethod
    def get_user_ratings(db: Session, user_id: str) -> List[UserInteraction]:
        """Get all ratings from a user"""
        return db.query(UserInteraction).filter(UserInteraction.user_id == user_id).all()

    @staticmethod
    def get_item_ratings(db: Session, item_id: str) -> List[UserInteraction]:
        """Get all ratings for a food item"""
        return db.query(UserInteraction).filter(UserInteraction.item_id == item_id).all()

    @staticmethod
    def get_rating(db: Session, user_id: str, item_id: str) -> Optional[UserInteraction]:
        """Get a specific rating"""
        return db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.item_id == item_id
        ).first()

    @staticmethod
    def delete_rating(db: Session, user_id: str, item_id: str) -> bool:
        """Delete a rating"""
        interaction = db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.item_id == item_id
        ).first()
        if not interaction:
            return False
        db.delete(interaction)
        db.commit()
        logger.info(f"Deleted rating: {user_id} → {item_id}")
        return True


# ==================== ANALYSIS CACHE OPERATIONS ====================

class AnalysisCacheRepository:
    """Repository for caching AI analysis results"""

    @staticmethod
    def cache_analysis(db: Session, food_hash: str, food_name: str,
                      analysis_result: dict, expires_at: Optional[datetime] = None):
        """Cache an analysis result"""
        cache = AnalysisCache(
            food_hash=food_hash,
            food_name=food_name,
            analysis_result=analysis_result,
            expires_at=expires_at
        )
        db.add(cache)
        db.commit()
        db.refresh(cache)
        logger.info(f"Cached analysis for: {food_name}")
        return cache

    @staticmethod
    def get_cached_analysis(db: Session, food_hash: str) -> Optional[AnalysisCache]:
        """Get cached analysis if it exists and hasn't expired"""
        cache = db.query(AnalysisCache).filter(AnalysisCache.food_hash == food_hash).first()
        if cache:
            # Check if expired
            if cache.expires_at and datetime.utcnow() > cache.expires_at:
                db.delete(cache)
                db.commit()
                return None
        return cache

    @staticmethod
    def clear_expired_cache(db: Session):
        """Remove all expired cache entries"""
        db.query(AnalysisCache).filter(
            AnalysisCache.expires_at < datetime.utcnow()
        ).delete()
        db.commit()
        logger.info("Cleared expired analysis cache")
