"""
SQLAlchemy ORM models for the restaurant recommendation system
Maps to PostgreSQL database tables
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from database import Base


# Association table for many-to-many relationship between users and favorite cuisines
user_favorite_cuisines = Table(
    'user_favorite_cuisines',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id'), primary_key=True),
    Column('cuisine', String, primary_key=True)
)

# Association table for many-to-many relationship between users and allergies
user_allergies = Table(
    'user_allergies',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id'), primary_key=True),
    Column('allergy', String, primary_key=True)
)

# Association table for many-to-many relationship between users and dietary preferences
user_dietary_preferences = Table(
    'user_dietary_preferences',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id'), primary_key=True),
    Column('preference', String, primary_key=True)
)

# Association table for many-to-many relationship between users and disliked ingredients
user_disliked_ingredients = Table(
    'user_disliked_ingredients',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id'), primary_key=True),
    Column('ingredient', String, primary_key=True)
)

# Association table for many-to-many relationship between food items and dietary tags
food_dietary_tags = Table(
    'food_dietary_tags',
    Base.metadata,
    Column('item_id', String, ForeignKey('food_items.item_id'), primary_key=True),
    Column('tag', String, primary_key=True)
)

# Association table for many-to-many relationship between food items and ingredients
food_ingredients = Table(
    'food_ingredients',
    Base.metadata,
    Column('item_id', String, ForeignKey('food_items.item_id'), primary_key=True),
    Column('ingredient', String, primary_key=True)
)


class User(Base):
    """User profile database model"""
    __tablename__ = "users"

    user_id = Column(String, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    email = Column(String(255), unique=True, nullable=True, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    dietary_preferences = relationship(
        "UserDietaryPreference",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    allergies = relationship(
        "UserAllergy",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    favorite_cuisines = relationship(
        "UserFavoriteCuisine",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    disliked_ingredients = relationship(
        "UserDislikedIngredient",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    interactions = relationship(
        "UserInteraction",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.user_id}: {self.name}>"


class UserDietaryPreference(Base):
    """User dietary preferences"""
    __tablename__ = "user_dietary_preferences_detail"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    preference = Column(String(50), nullable=False)

    user = relationship("User", back_populates="dietary_preferences")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('user_id', 'preference', name='unique_user_preference'),
    )


class UserAllergy(Base):
    """User allergies"""
    __tablename__ = "user_allergies_detail"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    allergy = Column(String(100), nullable=False)

    user = relationship("User", back_populates="allergies")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('user_id', 'allergy', name='unique_user_allergy'),
    )


class UserFavoriteCuisine(Base):
    """User favorite cuisines"""
    __tablename__ = "user_favorite_cuisines_detail"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False)

    user = relationship("User", back_populates="favorite_cuisines")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('user_id', 'cuisine', name='unique_user_cuisine'),
    )


class UserDislikedIngredient(Base):
    """User disliked ingredients"""
    __tablename__ = "user_disliked_ingredients_detail"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    ingredient = Column(String(100), nullable=False)

    user = relationship("User", back_populates="disliked_ingredients")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('user_id', 'ingredient', name='unique_user_ingredient'),
    )


class FoodItem(Base):
    """Food item database model"""
    __tablename__ = "food_items"

    item_id = Column(String, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    restaurant = Column(String(200), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False, index=True)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    dietary_tags = relationship(
        "FoodDietaryTag",
        back_populates="food_item",
        cascade="all, delete-orphan"
    )
    ingredients = relationship(
        "FoodIngredient",
        back_populates="food_item",
        cascade="all, delete-orphan"
    )
    nutrition = relationship(
        "FoodNutrition",
        back_populates="food_item",
        uselist=False,
        cascade="all, delete-orphan"
    )
    interactions = relationship(
        "UserInteraction",
        back_populates="food_item",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<FoodItem {self.item_id}: {self.name}>"


class FoodDietaryTag(Base):
    """Food item dietary tags"""
    __tablename__ = "food_dietary_tags_detail"

    id = Column(Integer, primary_key=True)
    item_id = Column(String, ForeignKey('food_items.item_id'), nullable=False, index=True)
    tag = Column(String(50), nullable=False)

    food_item = relationship("FoodItem", back_populates="dietary_tags")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('item_id', 'tag', name='unique_food_tag'),
    )


class FoodIngredient(Base):
    """Food item ingredients"""
    __tablename__ = "food_ingredients_detail"

    id = Column(Integer, primary_key=True)
    item_id = Column(String, ForeignKey('food_items.item_id'), nullable=False, index=True)
    ingredient = Column(String(100), nullable=False)

    food_item = relationship("FoodItem", back_populates="ingredients")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('item_id', 'ingredient', name='unique_food_ingredient'),
    )


class FoodNutrition(Base):
    """Nutrition information for food items"""
    __tablename__ = "food_nutrition"

    id = Column(Integer, primary_key=True)
    item_id = Column(String, ForeignKey('food_items.item_id'), unique=True, nullable=False, index=True)
    calories = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)  # grams
    carbs = Column(Float, nullable=False)    # grams
    fat = Column(Float, nullable=False)      # grams
    fiber = Column(Float, nullable=True)
    sugar = Column(Float, nullable=True)
    sodium = Column(Float, nullable=True)

    food_item = relationship("FoodItem", back_populates="nutrition")

    def __repr__(self):
        return f"<FoodNutrition {self.item_id}: {self.calories} cal>"


class UserInteraction(Base):
    """User interactions (ratings/reviews) with food items"""
    __tablename__ = "user_interactions"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    item_id = Column(String, ForeignKey('food_items.item_id'), nullable=False, index=True)
    rating = Column(Integer, nullable=False)  # 1-5 stars
    review = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="interactions")
    food_item = relationship("FoodItem", back_populates="interactions")

    def __repr__(self):
        return f"<UserInteraction {self.user_id} → {self.item_id}: {self.rating}⭐>"


class Restaurant(Base):
    """Restaurant information"""
    __tablename__ = "restaurants"

    restaurant_id = Column(String, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False)
    location = Column(String(300), nullable=True)
    rating = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Restaurant {self.restaurant_id}: {self.name}>"


class AnalysisCache(Base):
    """Cache for AI health analysis results to reduce API calls"""
    __tablename__ = "analysis_cache"

    id = Column(Integer, primary_key=True)
    food_hash = Column(String(64), unique=True, nullable=False, index=True)  # SHA256 hash of food item
    food_name = Column(String(200), nullable=False)
    analysis_result = Column(JSON, nullable=False)  # Cached analysis JSON
    created_at = Column(DateTime, server_default=func.now())
    expires_at = Column(DateTime, nullable=True)  # Optional expiry for refreshing analysis

    def __repr__(self):
        return f"<AnalysisCache {self.food_name}>"


class Transaction(Base):
    """Financial transactions for account funding and orders"""
    __tablename__ = "transactions"

    transaction_id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(50), nullable=False)  # 'fund_account', 'order_payment', 'refund'
    status = Column(String(20), nullable=False, default='pending')  # 'pending', 'completed', 'failed'
    payment_method = Column(String(50), nullable=True)  # 'bank_transfer', 'card', 'wallet'
    reference = Column(String(100), unique=True, nullable=True, index=True)  # External payment reference
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user = relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<Transaction {self.transaction_id}: {self.transaction_type} ₦{self.amount}>"


class AccountBalance(Base):
    """User account balance for internal wallet system"""
    __tablename__ = "account_balances"

    user_id = Column(String, ForeignKey('users.user_id'), primary_key=True, index=True)
    balance = Column(Float, nullable=False, default=0.0)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user = relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<AccountBalance {self.user_id}: ₦{self.balance}>"


class Order(Base):
    """User orders from restaurants"""
    __tablename__ = "orders"

    order_id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    restaurant_id = Column(String, ForeignKey('restaurants.restaurant_id'), nullable=False, index=True)
    total_amount = Column(Float, nullable=False)
    status = Column(String(20), nullable=False, default='pending')  # 'pending', 'confirmed', 'preparing', 'ready', 'delivered', 'cancelled'
    delivery_address = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    restaurant = relationship("Restaurant", foreign_keys=[restaurant_id])
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Order {self.order_id}: {self.status} ₦{self.total_amount}>"


class OrderItem(Base):
    """Individual items in an order"""
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(String, ForeignKey('orders.order_id'), nullable=False, index=True)
    item_id = Column(String, ForeignKey('food_items.item_id'), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(Float, nullable=False)  # Price at time of order
    subtotal = Column(Float, nullable=False)  # quantity * price

    # Relationships
    order = relationship("Order", back_populates="items")
    food_item = relationship("FoodItem", foreign_keys=[item_id])

    def __repr__(self):
        return f"<OrderItem {self.item_id} x{self.quantity}>"


class HealthGoal(Base):
    """User health and fitness goals"""
    __tablename__ = "health_goals"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    goal_type = Column(String(50), nullable=False)  # 'weight_loss', 'muscle_gain', 'heart_health', 'diabetes_management'
    target_value = Column(Float, nullable=True)  # Target metric value (e.g., target weight)
    current_value = Column(Float, nullable=True)  # Current metric value
    start_date = Column(DateTime, server_default=func.now())
    target_date = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default='active')  # 'active', 'completed', 'abandoned'
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user = relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<HealthGoal {self.user_id}: {self.goal_type}>"


class UserHealthProfile(Base):
    """Comprehensive health profile from onboarding"""
    __tablename__ = "user_health_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), unique=True, nullable=False, index=True)
    
    # Stage 1: Goals and General Health
    health_goal = Column(String(100), nullable=True)  # 'Lose Weight / Body Fat', 'Maintain Current Weight', etc.
    current_weight = Column(Float, nullable=True)  # in kg
    target_weight = Column(Float, nullable=True)  # in kg
    height = Column(Float, nullable=True)  # in cm
    activity_level = Column(String(50), nullable=True)  # 'Sedentary', 'Lightly Active', etc.
    
    # Stage 3: Food Habits and Lifestyle
    meal_frequency = Column(Integer, nullable=True)  # 1-5+
    cooking_frequency = Column(String(50), nullable=True)  # 'Mostly Cook at Home', etc.
    time_constraints = Column(JSON, nullable=True)  # ['Morning', 'Lunch', 'Evening']
    hydration_level = Column(String(20), nullable=True)  # 'Less than 1L', '1-2L', etc.
    
    # Onboarding status
    onboarding_completed = Column(Boolean, default=False, nullable=False)
    onboarding_completed_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user = relationship("User", foreign_keys=[user_id], backref="health_profile")

    def __repr__(self):
        return f"<UserHealthProfile {self.user_id}: {self.health_goal}>"


class UserHealthCondition(Base):
    """User health conditions and chronic issues"""
    __tablename__ = "user_health_conditions"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    condition = Column(String(100), nullable=False)  # 'Diabetes Type 1', 'High Blood Pressure', etc.
    severity = Column(String(20), nullable=True)  # 'Mild', 'Moderate', 'Severe'
    diagnosed_date = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationship
    user = relationship("User", foreign_keys=[user_id], backref="health_conditions")

    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('user_id', 'condition', name='unique_user_condition'),
    )

    def __repr__(self):
        return f"<UserHealthCondition {self.user_id}: {self.condition}>"


class NutritionLog(Base):
    """Daily nutrition logging for users"""
    __tablename__ = "nutrition_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    meal_type = Column(String(20), nullable=True)  # 'breakfast', 'lunch', 'dinner', 'snack'
    food_item_id = Column(String, ForeignKey('food_items.item_id'), nullable=True)
    food_name = Column(String(200), nullable=True)  # For manually entered foods
    calories = Column(Float, nullable=False, default=0.0)
    protein = Column(Float, nullable=False, default=0.0)
    carbs = Column(Float, nullable=False, default=0.0)
    fat = Column(Float, nullable=False, default=0.0)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    food_item = relationship("FoodItem", foreign_keys=[food_item_id])

    def __repr__(self):
        return f"<NutritionLog {self.user_id}: {self.date} - {self.calories}cal>"
