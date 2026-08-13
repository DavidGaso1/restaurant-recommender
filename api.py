"""
FastAPI REST API for Restaurant Recommendation System
Provides endpoints for recommendations, health analysis, and data management
"""


from fastapi import FastAPI, HTTPException, Depends, Query, Path, Body, status, UploadFile, File, Header

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Import recommendation system modules
from models.hybrid_recommender import HybridRecommender
from utils.data_loader import DataLoader
from utils.preprocessing import DataPreprocessor

from models.food_model import FoodItem as ChatFoodItem, FoodListResponse
from models_db import User

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Restaurant Recommendation System API",
    description="AI-powered restaurant and food recommendations with health insights",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Pydantic Models ====================

class DietaryPreference(str, Enum):
    """Dietary preference options"""
    vegetarian = "vegetarian"
    vegan = "vegan"
    keto = "keto"
    gluten_free = "gluten-free"
    pescatarian = "pescatarian"
    none = "none"


class NutritionInfo(BaseModel):
    """Nutrition information for a food item"""
    calories: float
    protein: float = Field(..., ge=0)
    carbs: float = Field(..., ge=0)
    fat: float = Field(..., ge=0)


class FoodItem(BaseModel):
    """Food item data model"""
    item_id: str
    name: str = Field(..., min_length=1, max_length=200)
    restaurant: str
    cuisine: str
    category: str
    dietary_tags: List[str] = []
    ingredients: List[str] = []
    nutrition: Optional[NutritionInfo] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "item_id": "food_001",
                "name": "Margherita Pizza",
                "restaurant": "Bella Italia",
                "cuisine": "Italian",
                "category": "Pizza",
                "dietary_tags": ["vegetarian"],
                "ingredients": ["tomato", "mozzarella", "basil"],
                "nutrition": {
                    "calories": 250,
                    "protein": 12,
                    "carbs": 35,
                    "fat": 8
                }
            }
        }
    }


class UserProfile(BaseModel):
    """User profile data model"""
    user_id: str
    name: str = Field(..., min_length=1, max_length=200)
    dietary_preferences: List[str] = []
    allergies: List[str] = []
    favorite_cuisines: List[str] = []
    disliked_ingredients: List[str] = []

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": "user_001",
                "name": "Alice Johnson",
                "dietary_preferences": ["vegetarian"],
                "allergies": ["nuts"],
                "favorite_cuisines": ["Italian", "Mediterranean"],
                "disliked_ingredients": ["mushrooms"]
            }
        }
    }


class UserInteraction(BaseModel):
    """User interaction (rating) data model"""
    user_id: str
    item_id: str
    rating: int = Field(..., ge=1, le=5)
    date: Optional[str] = None
    review: Optional[str] = None


class RecommendationRequest(BaseModel):
    """Request model for recommendations"""
    user_id: str
    top_n: int = Field(default=10, ge=1, le=50)
    filter_dietary: bool = True
    exclude_rated: bool = True

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": "user_001",
                "top_n": 10,
                "filter_dietary": True,
                "exclude_rated": True
            }
        }
    }


class HealthAnalysisRequest(BaseModel):
    """Request model for health analysis - supports both simple and detailed formats"""
    food_name: Optional[str] = None
    food_item: Optional[FoodItem] = None
    dietary_preference: Optional[str] = None
    analysis_depth: str = Field(default="standard", pattern="^(quick|standard|detailed)$")

    model_config = {
        "json_schema_extra": {
            "example": {
                "food_name": "Margherita Pizza",
                "dietary_preference": "vegetarian",
                "analysis_depth": "standard"
            }
        }
    }


class MealPlanRequest(BaseModel):
    """Request model for meal plan advice"""
    items: List[FoodItem]
    user_profile: UserProfile
    timeframe: str = Field(default="daily", pattern="^(daily|weekly)$")


class ChatRequest(BaseModel):
    """Request model for chat consultation"""
    question: str
    user_profile: Optional[UserProfile] = None
    session_id: str = "default"


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    user_id: str
    recommendations: List[Dict[str, Any]]
    count: int
    algorithm: str = "hybrid"


class HealthAnalysisResponse(BaseModel):
    """Response model for health analysis"""
    food_name: str
    health_score: int = Field(..., ge=0, le=100)
    nutritional_highlights: List[str]
    health_benefits: List[str]
    considerations: List[str]
    analysis_source: List[str]


class OnboardingStage1Request(BaseModel):
    """Request model for onboarding stage 1 - Goals and General Health"""
    user_id: str
    health_goal: str
    current_weight: float  # kg
    target_weight: float  # kg
    height: float  # cm
    activity_level: str
    health_conditions: List[str] = []


class OnboardingStage2Request(BaseModel):
    """Request model for onboarding stage 2 - Dietary Preferences"""
    user_id: str
    dietary_styles: List[str] = []
    allergies: List[str] = []
    disliked_foods: List[str] = []
    favorite_cuisines: List[str] = []


class OnboardingStage3Request(BaseModel):
    """Request model for onboarding stage 3 - Lifestyle Habits"""
    user_id: str
    meal_frequency: int
    cooking_frequency: str
    time_constraints: List[str] = []
    hydration_level: str


class OnboardingCompleteRequest(BaseModel):
    """Request model for marking onboarding as complete"""
    user_id: str



# ==================== Dependency Injection ====================

# Global instances (lazy loaded)
_recommender = None
_health_advisor = None
_data_loader = None


def get_recommender() -> HybridRecommender:
    """Get or initialize the recommender"""
    global _recommender
    if _recommender is None:
        logger.info("Initializing recommender...")
        loader = get_data_loader()
        users, items, interactions = loader.load_all_data()
        
        _recommender = HybridRecommender(collab_weight=0.5, content_weight=0.5)
        _recommender.fit(users, items, interactions)
        logger.info("Recommender initialized successfully")
    
    return _recommender


def get_health_advisor() -> "HealthAdvisor":
    """Get or initialize the health advisor.

    The AI Health Advisor was split out into its own repository
    (https://github.com/DavidGaso1/ai-nutrition-advisor) and is no longer
    bundled with this app. Health-analysis endpoints return 501 unless the
    advisor package is installed separately.
    """
    global _health_advisor
    if _health_advisor is None:
        try:
            from models.ai_health_advisor import HealthAdvisor
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=(
                    "The AI Health Advisor is not bundled with this repository. "
                    "See https://github.com/DavidGaso1/ai-nutrition-advisor."
                ),
            ) from exc
        logger.info("Initializing health advisor...")
        groq_key = os.getenv('GROQ_API_KEY', '')
        gemini_key = os.getenv('GEMINI_API_KEY', '')

        use_groq = bool(groq_key)
        use_gemini = bool(gemini_key)

        _health_advisor = HealthAdvisor(use_groq=use_groq, use_gemini=use_gemini)
        logger.info(f"Health advisor initialized (Groq: {use_groq}, Gemini: {use_gemini})")
    
    return _health_advisor


def get_data_loader() -> DataLoader:
    """Get or initialize the data loader"""
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader()
    return _data_loader


# Sample food data for Chat and Fallback
sample_foods = [
    ChatFoodItem(
        id='food_001',
        name='Grilled Chicken Salad',
        image_url='https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=500&q=80',
        short_description='A protein-rich salad with fresh greens and vinaigrette.',
        diet_link='/restaurant/food_001'
    ),
    ChatFoodItem(
        id='food_002',
        name='Quinoa Buddha Bowl',
        image_url='https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=500&q=80',
        short_description='A colorful bowl with quinoa, veggies, and tahini sauce.',
        diet_link='/restaurant/food_002'
    ),
    ChatFoodItem(
        id='food_003',
        name='Avocado Toast',
        image_url='https://images.unsplash.com/photo-1588137372308-15f75323ca8d?auto=format&fit=crop&w=500&q=80',
        short_description='Whole grain toast topped with mashed avocado and seeds.',
        diet_link='/restaurant/food_003'
    ),
    ChatFoodItem(
        id='food_004',
        name='Okro Soup',
        image_url='https://upload.wikimedia.org/wikipedia/commons/thumb/6/66/Okro_soup_with_Eba.jpg/800px-Okro_soup_with_Eba.jpg',
        short_description='A traditional Nigerian soup made with okra, vegetables, and spices. Great for weight loss due to low calories.',
        diet_link='/restaurant/food_004'
    ),
    ChatFoodItem(
        id='food_005',
        name='Moi Moi',
        image_url='https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Moi_Moi.jpg/800px-Moi_Moi.jpg',
        short_description='Steamed bean pudding made from black-eyed peas, onions, and fresh ground peppers.',
        diet_link='/restaurant/food_005'
    ),
    ChatFoodItem(
        id='food_006',
        name='Jollof Rice',
        image_url='https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Jollof_Rice_with_Chicken.jpg/800px-Jollof_Rice_with_Chicken.jpg',
        short_description='A popular West African rice dish cooked in a flavorful tomato-based stew.',
        diet_link='/restaurant/food_006'
    ),
]


# ==================== Health Check ====================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Restaurant Recommendation System API",
        "version": "2.0.0"
    }


@app.get("/api/health", tags=["Health"])
async def api_health():
    """Detailed health check with system status"""
    try:
        loader = get_data_loader()
        users, items, interactions = loader.load_all_data()
        
        return {
            "status": "healthy",
            "service": "Restaurant Recommendation System API",
            "version": "2.0.0",
            "database": {
                "users": len(users),
                "items": len(items),
                "interactions": len(interactions)
            },
            "ai_features": {
                "groq_enabled": bool(os.getenv('GROQ_API_KEY')),
                "gemini_enabled": bool(os.getenv('GEMINI_API_KEY'))
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Service unavailable"
        )


# ==================== Recommendation Endpoints ====================

@app.post("/api/recommendations", 
          response_model=RecommendationResponse,
          tags=["Recommendations"],
          summary="Get personalized recommendations")
async def get_recommendations(request: RecommendationRequest):
    """
    Get personalized food recommendations for a user.
    
    **Parameters:**
    - `user_id`: User identifier
    - `top_n`: Number of recommendations (1-50)
    - `filter_dietary`: Filter based on dietary preferences
    - `exclude_rated`: Exclude already-rated items
    
    **Returns:** List of recommended food items with scores
    """
    try:
        recommender = get_recommender()
        recommendations = recommender.recommend(
            user_id=request.user_id,
            top_n=request.top_n,
            filter_dietary=request.filter_dietary,
            exclude_rated=request.exclude_rated
        )
        
        return RecommendationResponse(
            user_id=request.user_id,
            recommendations=recommendations,
            count=len(recommendations),
            algorithm="hybrid"
        )
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get recommendations: {str(e)}"
        )


@app.get("/api/recommendations/{user_id}",
         response_model=RecommendationResponse,
         tags=["Recommendations"],
         summary="Get recommendations for user (GET)")
async def get_recommendations_get(
    user_id: str = Path(..., description="User ID"),
    top_n: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    filter_dietary: bool = Query(True, description="Filter by dietary preferences"),
    exclude_rated: bool = Query(True, description="Exclude rated items")
):
    """
    Get recommendations using GET request.
    
    **Query Parameters:**
    - `top_n`: Number of recommendations (default: 10)
    - `filter_dietary`: Filter by dietary preferences (default: true)
    - `exclude_rated`: Exclude already-rated items (default: true)
    """
    request = RecommendationRequest(
        user_id=user_id,
        top_n=top_n,
        filter_dietary=filter_dietary,
        exclude_rated=exclude_rated
    )
    return await get_recommendations(request)


@app.get("/api/trending",
         tags=["Recommendations"],
         summary="Get trending food items")
async def get_trending(
    days: int = Query(30, ge=1, le=365, description="Days to look back"),
    top_n: int = Query(10, ge=1, le=50, description="Number of items")
):
    """
    Get trending food items based on recent interactions.
    
    **Query Parameters:**
    - `days`: Time window in days (1-365)
    - `top_n`: Number of trending items (1-50)
    """
    try:
        recommender = get_recommender()
        trending = recommender.get_trending_items(time_window_days=days, top_n=top_n)
        
        return {
            "trending_items": trending,
            "count": len(trending),
            "time_window_days": days
        }
    except Exception as e:
        logger.error(f"Trending items error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get trending items: {str(e)}"
        )


@app.get("/api/similar/{item_id}",
         tags=["Recommendations"],
         summary="Find similar items")
async def get_similar_items(
    item_id: str = Path(..., description="Item ID"),
    top_n: int = Query(5, ge=1, le=50, description="Number of similar items")
):
    """
    Find food items similar to a given item.
    
    **Parameters:**
    - `item_id`: The reference food item ID
    - `top_n`: Number of similar items to return
    """
    try:
        recommender = get_recommender()
        similar = recommender.recommend_similar_to_item(item_id, top_n=top_n)
        
        return {
            "reference_item": item_id,
            "similar_items": similar,
            "count": len(similar)
        }
    except Exception as e:
        logger.error(f"Similar items error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to find similar items: {str(e)}"
        )


# ==================== Health Analysis Endpoints ====================

@app.post("/api/analyze/food",
          tags=["Health Analysis"],
          summary="Analyze food item health benefits")
async def analyze_food_health(request: HealthAnalysisRequest):
    """
    Analyze health benefits and nutritional value of a food item.
    
    **Simple Format (frontend):**
    - `food_name`: Name of the food item
    - `dietary_preference`: Optional dietary preference
    - `analysis_depth`: Analysis detail level (quick/standard/detailed)
    
    **Detailed Format:**
    - `food_item`: Full food item object with nutrition details
    - `analysis_depth`: Analysis detail level
    
    **Returns:** Health score, benefits, considerations, and AI insights
    """
    try:
        health_advisor = get_health_advisor()
        
        # Handle simple format (from frontend)
        if request.food_name:
            food_data = {
                "name": request.food_name,
                "nutrition": {}
            }
        # Handle detailed format
        elif request.food_item:
            food_data = request.food_item.model_dump()
        else:
            raise ValueError("Either food_name or food_item must be provided")
        
        # Use async version for proper event loop handling
        try:
            analysis = await health_advisor.analyze_food_item(
                food_data,
                user_profile=None,
                analysis_depth=request.analysis_depth
            )
        except:
            # Fallback to local rule-based analysis if AI analysis fails
            food_name = request.food_name or (request.food_item.name if request.food_item else "Unknown")
            analysis = {
                "food_name": food_name,
                "health_score": 75,
                "nutritional_highlights": [f"Standard nutritional profile for {food_name}", "Contains essential macronutrients"],
                "health_benefits": ["Provides energy and nutrients", "Part of a balanced diet"],
                "considerations": ["Check for specific allergens", "Consume in moderation as part of a varied diet"],
                "analysis_source": ["local_fallback"]
            }
        
        return {
            "food_name": analysis.get('food_name', request.food_name or (request.food_item.name if request.food_item else "Unknown")),
            "health_score": analysis.get('health_score', 7),
            "nutritional_highlights": analysis.get('nutritional_highlights', []),
            "health_benefits": analysis.get('health_benefits', []),
            "considerations": analysis.get('considerations', []),
            "analysis_source": analysis.get('analysis_source', ['local'])
        }
    except Exception as e:
        logger.error(f"Food analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to analyze food: {str(e)}"
        )


@app.post("/api/analyze/meal-plan",
          tags=["Health Analysis"],
          summary="Get meal plan health advice")
async def analyze_meal_plan(request: MealPlanRequest):
    """
    Get comprehensive health advice for a meal plan.
    
    **Request Body:**
    - `items`: List of food items in the meal plan
    - `user_profile`: User's dietary profile
    - `timeframe`: Daily or weekly meal plan
    
    **Returns:** Nutritional balance, health tips, and AI recommendations
    """
    try:
        health_advisor = get_health_advisor()
        
        advice = await health_advisor.generate_meal_plan_advice(
            [item.model_dump() for item in request.items],
            user_profile=request.user_profile.model_dump(),
            timeframe=request.timeframe
        )
        
        return {
            "overall_balance": advice.get('overall_balance', {}),
            "health_tips": advice.get('health_tips', []),
            "analysis_source": advice.get('analysis_source', ['local']),
            "recommendations": advice
        }
    except Exception as e:
        logger.error(f"Meal plan analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to analyze meal plan: {str(e)}"
        )


@app.post("/api/analyze/image",
          tags=["Health Analysis"],
          summary="Analyze food from image")
async def analyze_food_image(
    file: UploadFile = File(...),
    user_profile: Optional[str] = Body(None)
):
    """
    Analyze a food image to identify contents and nutritional value.
    Then search NutriDine database for matching menu items.
    
    **Backend Process:**
    A. Identify the Food: Use Vision API (Gemini) to process uploaded image
    B. Search the Gallery: Use identified food name to search NutriDine database
    
    **Parameters:**
    - `file`: Image file (JPEG/PNG)
    - `user_profile`: Optional JSON string of user profile
    
    **Returns:**
    {
        "food_name": "Jollof Rice",
        "estimated_calories": 450,
        "macros": {...},
        "health_score": 88,
        "benefits": [...],
        "concerns": [...],
        "matched_item": {  // Only present if found in NutriDine database
            "item_id": "food_023",
            "name": "Jollof Rice with Chicken",
            "restaurant": "Mama Put Kitchen",
            "cuisine": "Nigerian",
            ...
        }
    }
    """
    try:
        health_advisor = get_health_advisor()
        
        # Read image file
        contents = await file.read()
        
        # Parse user profile if provided
        profile_dict = None
        if user_profile:
            import json
            try:
                profile_dict = json.loads(user_profile)
            except:
                pass
        
        # ============================================
        # A. IDENTIFY THE FOOD using Vision API
        # ============================================
        logger.info("Starting food image analysis...")
        analysis = await health_advisor.analyze_food_image(
            image_data=contents,
            mime_type=file.content_type,
            user_profile=profile_dict
        )
        
        food_name = analysis.get('food_name', '')
        logger.info(f"Food identified: {food_name}")
        
        # ============================================
        # B. SEARCH THE NUTRIDINE DATABASE
        # ============================================
        if food_name:
            try:
                loader = get_data_loader()
                _, items, _ = loader.load_all_data()
                
                search_term = food_name.lower().strip()
                matched_item = None
                
                logger.info(f"Searching NutriDine database for: '{search_term}'")
                logger.info(f"Total items in database: {len(items)}")
                
                # Strategy 1: Exact match
                matched_item = next((i for i in items if i['name'].lower().strip() == search_term), None)
                
                if matched_item:
                    logger.info(f"✓ Exact match found: {matched_item['name']}")
                else:
                    # Strategy 2: Partial match (food name contains search term)
                    matched_item = next((i for i in items if search_term in i['name'].lower()), None)
                    
                    if matched_item:
                        logger.info(f"✓ Partial match found: {matched_item['name']}")
                    else:
                        # Strategy 3: Reverse partial match (search term contains food name)
                        matched_item = next((i for i in items if i['name'].lower() in search_term), None)
                        
                        if matched_item:
                            logger.info(f"✓ Reverse partial match found: {matched_item['name']}")
                        else:
                            # Strategy 4: Word-based matching (any word matches)
                            search_words = set(search_term.split())
                            for item in items:
                                item_words = set(item['name'].lower().split())
                                if search_words & item_words:  # If any words match
                                    matched_item = item
                                    logger.info(f"✓ Word-based match found: {matched_item['name']}")
                                    break
                
                # Add matched item to analysis result
                if matched_item:
                    analysis['matched_item'] = matched_item
                    logger.info(f"SUCCESS: Matched item added to response - {matched_item['name']} (ID: {matched_item['item_id']})")
                else:
                    logger.warning(f"No match found in NutriDine database for: '{food_name}'")
                    
            except Exception as e:
                logger.error(f"Failed to search for matched item: {e}")
                # Don't fail the whole request if search fails
        else:
            logger.warning("No food name identified from image")
        
        return analysis
        
    except Exception as e:
        logger.error(f"Image analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to analyze image: {str(e)}"
        )


@app.post("/api/chat",
          tags=["Health Analysis"],
          summary="Chat with AI Health Advisor")
async def chat_consultation(request: ChatRequest):
    """
    Interactive chat with the AI Health Advisor (RAG-enabled).
    Now includes PlanAgent for handling diet plan updates.
    """
    try:
        # Check if the message is plan-related
        plan_keywords = ['plan', 'diet', 'change', 'update', 'keto', 'vegan', 'weight loss', 'muscle gain']
        is_plan_query = any(keyword in request.question.lower() for keyword in plan_keywords)
        
        if is_plan_query:
            # Use PlanAgent for plan-related queries
            try:
                from models.plan_agent import PlanAgent
                agent = PlanAgent()
                user_id = request.user_profile.user_id if request.user_profile else "default_user"
                
                response_text = await agent.process_message(user_id, request.question)
                
                return {
                    'question': request.question,
                    'answer': response_text,
                    'source': ['plan_agent'],
                    'session_id': request.session_id,
                    'agent_used': True
                }
            except Exception as agent_error:
                logger.warning(f"PlanAgent failed, falling back to regular chat: {agent_error}")
                # Fall through to regular chat
        
        # Regular chat flow
        health_advisor = get_health_advisor()
        
        profile_dict = request.user_profile.model_dump() if request.user_profile else None
        
        response = await health_advisor.chat_consultation(
            user_question=request.question,
            user_profile=profile_dict,
            session_id=request.session_id,
            available_foods=[food.model_dump() for food in sample_foods]
        )
        
        return response
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process chat: {str(e)}"
        )


# ==================== Restaurant Analyzer Endpoints ====================

# Lazy-loaded analyzer instance
_restaurant_analyzer = None

def get_restaurant_analyzer():
    """Get or initialize the restaurant analyzer"""
    global _restaurant_analyzer
    if _restaurant_analyzer is None:
        from restaurant_analyzer import RestaurantAnalyzer
        _restaurant_analyzer = RestaurantAnalyzer()
        logger.info("RestaurantAnalyzer initialized")
    return _restaurant_analyzer


class LocationRequest(BaseModel):
    """Location query for restaurant recommendations"""
    latitude: float = Field(default=9.0765, description="Latitude (default: Abuja)")
    longitude: float = Field(default=7.3986, description="Longitude (default: Abuja)")
    neighborhood: Optional[str] = Field(None, description="Neighborhood name")
    max_distance_km: float = Field(default=10.0, ge=1, le=50, description="Max distance in km")


class RestaurantRecommendRequest(BaseModel):
    """Request for location-based restaurant recommendations"""
    user_id: str
    location: Optional[LocationRequest] = None
    top_n: int = Field(default=10, ge=1, le=50)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": "ND-001",
                "location": {
                    "latitude": 9.0765,
                    "longitude": 7.3986,
                    "neighborhood": "Wuse",
                    "max_distance_km": 10
                },
                "top_n": 10
            }
        }
    }


class CuisineByTimeRequest(BaseModel):
    """Request for time-based cuisine suggestions"""
    user_id: str
    time_hour: Optional[int] = Field(None, ge=0, le=23, description="Hour (0-23)")
    day_of_week: Optional[str] = Field(None, description="Day name (e.g., 'saturday')")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": "ND-001",
                "time_hour": 19,
                "day_of_week": "saturday"
            }
        }
    }


@app.post("/api/restaurant/recommend",
          tags=["Restaurant Analyzer"],
          summary="Get restaurant recommendations by location")
async def recommend_restaurants(request: RestaurantRecommendRequest):
    """
    Get restaurant recommendations based on user profile and location.
    
    Uses location-based filtering, dietary restrictions, and time-of-day
    scoring to provide personalized restaurant recommendations.
    
    **Request Body:**
    - `user_id`: User ID (ND-format)
    - `location`: Optional location query with coordinates
    - `top_n`: Number of restaurants to return (1-50)
    
    **Returns:** 
    - List of recommended restaurants with distances and scores
    - User's current meal type based on time
    """
    try:
        analyzer = get_restaurant_analyzer()
        
        # Convert location request
        location = None
        if request.location:
            from restaurant_analyzer import LocationQuery
            location = LocationQuery(
                latitude=request.location.latitude,
                longitude=request.location.longitude,
                neighborhood=request.location.neighborhood,
                max_distance_km=request.location.max_distance_km
            )
        
        result = analyzer.recommend_restaurants(
            user_id=request.user_id,
            location=location,
            top_n=request.top_n
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result["error"]
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Restaurant recommendation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get restaurant recommendations: {str(e)}"
        )


@app.post("/api/cuisine/suggest",
          tags=["Restaurant Analyzer"],
          summary="Get cuisine suggestions by time and day")
async def suggest_cuisine_by_time(request: CuisineByTimeRequest):
    """
    Get cuisine recommendations based on time of day and day of week.
    
    Takes into account:
    - User's regional cuisine preferences
    - Time-appropriate meal types (breakfast, lunch, dinner, snack)
    - Weekend vs weekday preferences
    
    **Request Body:**
    - `user_id`: User ID (ND-format)
    - `time_hour`: Optional hour (0-23) to override current time
    - `day_of_week`: Optional day name to override (e.g., 'saturday')
    
    **Returns:** Ranked list of cuisines with scores
    """
    try:
        analyzer = get_restaurant_analyzer()
        
        result = analyzer.recommend_cuisine_by_time(
            user_id=request.user_id,
            time_override=request.time_hour,
            day_override=request.day_of_week
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result["error"]
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cuisine suggestion error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to suggest cuisines: {str(e)}"
        )


@app.get("/api/restaurant/{restaurant_name}/analyze/{user_id}",
         tags=["Restaurant Analyzer"],
         summary="Analyze restaurant menu for user")
async def analyze_restaurant_menu(
    restaurant_name: str = Path(..., description="Restaurant name"),
    user_id: str = Path(..., description="User ID")
):
    """
    Analyze a restaurant's menu for a specific user's health needs.
    
    Categorizes menu items as:
    - **Safe**: No allergens or restrictions
    - **Caution**: Contains disliked ingredients
    - **Avoid**: Contains allergens
    
    **Path Parameters:**
    - `restaurant_name`: Name of the restaurant
    - `user_id`: User ID (ND-format)
    
    **Returns:** Menu analysis with safe/caution/avoid categories
    """
    try:
        analyzer = get_restaurant_analyzer()
        
        # URL decode the restaurant name
        import urllib.parse
        decoded_name = urllib.parse.unquote(restaurant_name)
        
        result = analyzer.analyze_menu_for_user(
            restaurant_name=decoded_name,
            user_id=user_id
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result["error"]
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Menu analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to analyze menu: {str(e)}"
        )


@app.get("/api/users/{user_id}/health-profile",
         tags=["Restaurant Analyzer"],
         summary="Get user's enhanced health profile")
async def get_user_health_profile(user_id: str = Path(..., description="User ID")):
    """
    Get user's enhanced health profile including:
    - Health goals and BMI
    - Dietary preferences and restrictions
    - Food allergies with severity levels
    - Location and regional cuisine preferences
    
    **Path Parameters:**
    - `user_id`: User ID (ND-format)
    
    **Returns:** Complete user health profile
    """
    try:
        analyzer = get_restaurant_analyzer()
        
        profile = analyzer.get_user_profile(user_id)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User '{user_id}' not found"
            )
        
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Health profile error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get health profile: {str(e)}"
        )


# ==================== Data Management Endpoints ====================

@app.get("/api/users/{user_id}",
         response_model=UserProfile,
         tags=["Data Management"],
         summary="Get user profile")
async def get_user(user_id: str = Path(..., description="User ID")):
    """Get user profile by ID"""
    try:
        loader = get_data_loader()
        users, _, _ = loader.load_all_data()
        user = loader.get_user_by_id(users, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User '{user_id}' not found"
            )
        
        return UserProfile(**user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get user: {str(e)}"
        )


@app.get("/api/items/{item_id}",
         response_model=FoodItem,
         tags=["Data Management"],
         summary="Get food item details")
async def get_item(item_id: str = Path(..., description="Item ID")):
    """Get food item details by ID"""
    try:
        loader = get_data_loader()
        _, items, _ = loader.load_all_data()
        item = loader.get_item_by_id(items, item_id)
        
        if not item:
            # Fallback: Check sample_foods
            sample = next((f for f in sample_foods if f.id == item_id), None)
            if sample:
                # Convert ChatFoodItem to FoodItem
                return FoodItem(
                    item_id=sample.id,
                    name=sample.name,
                    restaurant="Health Advisor Selection",
                    cuisine="Healthy",
                    category="Special",
                    dietary_tags=["Healthy", "Recommended"],
                    ingredients=["Fresh Ingredients"],
                    nutrition=NutritionInfo(calories=300, protein=15, carbs=30, fat=10) # Placeholder
                )

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item '{item_id}' not found"
            )
        
        return FoodItem(**item)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get item error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get item: {str(e)}"
        )


@app.get("/api/items",
         tags=["Data Management"],
         summary="List all food items")
async def list_items(
    cuisine: Optional[str] = Query(None, description="Filter by cuisine"),
    dietary_tag: Optional[str] = Query(None, description="Filter by dietary tag"),
    q: Optional[str] = Query(None, description="Search query (name or restaurant)"),
    skip: int = Query(0, ge=0, description="Skip items"),
    limit: int = Query(20, ge=1, le=100, description="Limit results")
):
    """List all food items with optional filtering"""
    try:
        loader = get_data_loader()
        _, items, _ = loader.load_all_data()
        
        # Apply filters
        filtered_items = items
        
        # Handle multiple cuisines (comma-separated)
        if cuisine:
            cuisine_list = [c.strip().lower() for c in cuisine.split(',') if c.strip()]
            if cuisine_list:
                filtered_items = [
                    i for i in filtered_items 
                    if i.get('cuisine', '').lower() in cuisine_list
                ]
        
        # Handle multiple dietary tags (comma-separated)
        if dietary_tag:
            tag_list = [t.strip().lower() for t in dietary_tag.split(',') if t.strip()]
            if tag_list:
                filtered_items = [
                    i for i in filtered_items 
                    if any(tag.lower() in [dt.lower() for dt in i.get('dietary_tags', [])] for tag in tag_list)
                ]
        
        # Search query
        if q:
            search_term = q.lower()
            filtered_items = [
                i for i in filtered_items 
                if search_term in i.get('name', '').lower() or 
                   search_term in i.get('restaurant', '').lower()
            ]
        
        # Pagination
        total = len(filtered_items)
        items_page = filtered_items[skip:skip + limit]
        
        return {
            "items": items_page,
            "total": total,
            "skip": skip,
            "limit": limit,
            "count": len(items_page)
        }
    except Exception as e:
        logger.error(f"List items error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to list items: {str(e)}"
        )


@app.post("/api/interactions",
          status_code=status.HTTP_201_CREATED,
          tags=["Data Management"],
          summary="Record user interaction")
async def create_interaction(interaction: UserInteraction):
    """
    Record a user interaction (rating, review).
    
    **Request Body:**
    - `user_id`: User ID
    - `item_id`: Food item ID
    - `rating`: Rating from 1-5 stars
    - `date`: Optional interaction date
    - `review`: Optional written review
    """
    try:
        loader = get_data_loader()
        _, _, interactions = loader.load_all_data()
        
        # Add new interaction
        interactions.append(interaction.model_dump())
        
        # Save interactions
        loader.save_interactions(interactions)
        
        return {
            "status": "created",
            "interaction": interaction.model_dump()
        }
    except Exception as e:
        logger.error(f"Create interaction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create interaction: {str(e)}"
        )


@app.get("/api/users",
         tags=["Data Management"],
         summary="List all users")
async def list_users(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    """List all users with pagination"""
    try:
        loader = get_data_loader()
        users, _, _ = loader.load_all_data()
        
        total = len(users)
        users_page = users[skip:skip + limit]
        
        return {
            "users": users_page,
            "total": total,
            "skip": skip,
            "limit": limit,
            "count": len(users_page)
        }
    except Exception as e:
        logger.error(f"List users error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to list users: {str(e)}"
        )


# ==================== Error Handlers ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Catch-all exception handler"""
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )




# ==================== Authentication Endpoints ====================

from models.user_model import (
    UserCreate, UserResponse, TokenResponse, UserLogin,
    PhoneSendOTPRequest, PhoneVerifyOTPRequest,
    GoogleAuthRequest, AppleAuthRequest,
    AuthProvider, create_user as create_user_mock, get_user_by_id as get_user_by_id_mock, get_user_by_phone
)
from auth import (
    create_access_token, verify_token,
    generate_otp, store_otp, verify_otp,
    hash_password, verify_password
)
from repositories import UserRepository
from database import get_db
from sqlalchemy.orm import Session

@app.post("/api/auth/register",
          response_model=TokenResponse,
          tags=["Authentication"],
          summary="Register new user")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user with email and password.
    """
    try:
        # Check if user exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        hashed_pw = hash_password(user_data.password) if user_data.password else None
        
        # Create user ID
        import uuid
        user_id = f"email_{uuid.uuid4()}"
        
        # Create user
        user = UserRepository.create_user(
            db=db,
            user_id=user_id,
            name=user_data.name,
            email=user_data.email,
            phone=user_data.phone,
            password_hash=hashed_pw
        )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.user_id, "email": user.email}
        )
        
        # Convert DB user to Pydantic model
        user_response = UserResponse(
            id=user.user_id,
            name=user.name,
            email=user.email,
            phone=user.phone,
            auth_provider="email",
            created_at=user.created_at.isoformat() if user.created_at else None
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user_response
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )

@app.post("/api/auth/login",
          response_model=TokenResponse,
          tags=["Authentication"],
          summary="Login with email/password")
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login with email and password.
    """
    try:
        # Find user
        user = db.query(User).filter(User.email == login_data.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not user.password_hash or not verify_password(login_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.user_id, "email": user.email}
        )
        
        # Convert DB user to Pydantic model
        user_response = UserResponse(
            id=user.user_id,
            name=user.name,
            email=user.email,
            auth_provider="email",
            created_at=user.created_at.isoformat() if user.created_at else None
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user_response
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Login failed: {str(e)}"
        )
@app.post("/api/auth/phone/send-otp",
          tags=["Authentication"],
          summary="Send OTP to phone number")
async def send_phone_otp(request: PhoneSendOTPRequest):
    """
    Send OTP verification code to phone number.
    
    **Request Body:**
    - `phone_number`: Phone number with country code (e.g., +1234567890)
    
    **Returns:** Success message
    """
    try:
        # Generate OTP
        otp = generate_otp()
        
        # Store OTP
        store_otp(request.phone_number, otp)
        
        # In production, send OTP via SMS (Twilio, AWS SNS, etc.)
        # For demo, we'll log it
        logger.info(f"OTP for {request.phone_number}: {otp}")
        
        return {
            "success": True,
            "message": "Verification code sent successfully",
            "phone_number": request.phone_number,
            # For demo purposes only - remove in production!
            "otp": otp
        }
    except Exception as e:
        logger.error(f"Send OTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to send verification code: {str(e)}"
        )


@app.post("/api/auth/phone/verify-otp",
          response_model=TokenResponse,
          tags=["Authentication"],
          summary="Verify OTP and sign in")
async def verify_phone_otp(request: PhoneVerifyOTPRequest):
    """
    Verify OTP and create/login user.
    
    **Request Body:**
    - `phone_number`: Phone number with country code
    - `otp`: 6-digit verification code
    
    **Returns:** Access token and user data
    """
    try:
        # Verify OTP
        if not verify_otp(request.phone_number, request.otp):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification code"
            )
        
        # Check if user exists
        user = get_user_by_phone(request.phone_number)
        
        if not user:
            # Create new user
            user_data = UserCreate(
                name=f"User {request.phone_number[-4:]}",
                phone=request.phone_number,
                auth_provider=AuthProvider.phone,
                avatar=f"https://ui-avatars.com/api/?name=User+{request.phone_number[-4:]}&background=10b981&color=fff"
            )
            user = create_user(user_data)
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.id, "phone": request.phone_number}
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verify OTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to verify code: {str(e)}"
        )


@app.post("/api/auth/google",
          response_model=TokenResponse,
          tags=["Authentication"],
          summary="Google OAuth sign in")
async def google_auth(request: GoogleAuthRequest):
    """
    Authenticate with Google OAuth.
    
    **Request Body:**
    - `id_token`: Google ID token from frontend
    
    **Returns:** Access token and user data
    """
    try:
        # In production, verify Google ID token
        # from google.oauth2 import id_token
        # from google.auth.transport import requests
        # idinfo = id_token.verify_oauth2_token(request.id_token, requests.Request(), GOOGLE_CLIENT_ID)
        
        # For demo, create mock user
        mock_email = "user@gmail.com"
        
        # Create or get user
        user_data = UserCreate(
            name="Google User",
            email=mock_email,
            auth_provider=AuthProvider.google,
            provider_id="google_123",
            avatar="https://ui-avatars.com/api/?name=Google+User&background=4285f4&color=fff"
        )
        user = create_user(user_data)
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.id, "email": mock_email}
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Google authentication failed: {str(e)}"
        )


@app.post("/api/auth/apple",
          response_model=TokenResponse,
          tags=["Authentication"],
          summary="Apple Sign In")
async def apple_auth(request: AppleAuthRequest):
    """
    Authenticate with Apple Sign In.
    
    **Request Body:**
    - `id_token`: Apple ID token from frontend
    - `user_data`: Optional user data from Apple
    
    **Returns:** Access token and user data
    """
    try:
        # In production, verify Apple ID token
        # Decode and verify the JWT token from Apple
        
        # For demo, create mock user
        mock_email = "user@privaterelay.appleid.com"
        
        # Create or get user
        user_data = UserCreate(
            name="Apple User",
            email=mock_email,
            auth_provider=AuthProvider.apple,
            provider_id="apple_123",
            avatar="https://ui-avatars.com/api/?name=Apple+User&background=000000&color=fff"
        )
        user = create_user(user_data)
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.id, "email": mock_email}
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
    except Exception as e:
        logger.error(f"Apple auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Apple authentication failed: {str(e)}"
        )


@app.get("/api/auth/me",
         response_model=UserResponse,
         tags=["Authentication"],
         summary="Get current user")
async def get_current_user(authorization: str = Header(None)):
    """
    Get current authenticated user from token.
    
    **Headers:**
    - `Authorization`: Bearer token
    
    **Returns:** Current user data
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    
    # Verify token
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    # Get user
    user_id = payload.get("sub")
    user = get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


# ==================== Root Endpoint ====================

@app.get("/", tags=["Info"])
async def root():
    """API information and documentation links"""
    return {
        "name": "Restaurant Recommendation System API",
        "version": "2.0.0",
        "description": "AI-powered food recommendations with health insights",
        "docs": "/api/docs",
        "redoc": "/api/redoc",
        "health": "/api/health",
        "base_url": "/api"
    }






# ==================== Database Admin Endpoints ====================

@app.post("/api/admin/init-db",
          tags=["Admin"],
          summary="Initialize database tables")
async def initialize_database():
    """Create all database tables (safe to run multiple times)"""
    try:
        from database import init_db
        init_db()
        return {
            "success": True,
            "message": "Database tables initialized successfully"
        }
    except Exception as e:
        logger.error(f"Database init error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize database: {str(e)}"
        )


@app.get("/api/onboarding/status/{user_id}",
          tags=["Onboarding"],
          summary="Check onboarding status")
async def get_onboarding_status(user_id: str):
    """Check if user has completed onboarding"""
    try:
        from database import SessionLocal
        from models_db import UserHealthProfile
        
        db = SessionLocal()
        try:
            profile = db.query(UserHealthProfile).filter_by(user_id=user_id).first()
            
            if not profile:
                return {
                    "onboarding_completed": False,
                    "message": "Onboarding not started"
                }
            
            return {
                "onboarding_completed": profile.onboarding_completed,
                "completed_at": profile.onboarding_completed_at.isoformat() if profile.onboarding_completed_at else None
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Check onboarding status error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check onboarding status: {str(e)}"
        )


@app.get("/api/user/profile/{user_id}",
          tags=["User"],
          summary="Get complete user profile")
async def get_user_profile(user_id: str):
    """Get complete user profile including onboarding data"""
    try:
        from database import SessionLocal
        from models_db import (UserHealthProfile, UserHealthCondition, UserDietaryPreference,
                               UserAllergy, UserFavoriteCuisine, UserDislikedIngredient)
        
        db = SessionLocal()
        try:
            profile_data = {}
            
            # Get health profile
            health_profile = db.query(UserHealthProfile).filter_by(user_id=user_id).first()
            if health_profile:
                profile_data['health_profile'] = {
                    'health_goal': health_profile.health_goal,
                    'current_weight': health_profile.current_weight,
                    'target_weight': health_profile.target_weight,
                    'height': health_profile.height,
                    'activity_level': health_profile.activity_level,
                    'meal_frequency': health_profile.meal_frequency,
                    'cooking_frequency': health_profile.cooking_frequency,
                    'time_constraints': health_profile.time_constraints,
                    'hydration_level': health_profile.hydration_level,
                    'onboarding_completed': health_profile.onboarding_completed
                }
            
            # Get health conditions
            conditions = db.query(UserHealthCondition).filter_by(user_id=user_id).all()
            profile_data['health_conditions'] = [c.condition for c in conditions]
            
            # Get dietary preferences
            dietary_prefs = db.query(UserDietaryPreference).filter_by(user_id=user_id).all()
            profile_data['dietary_preferences'] = [p.preference for p in dietary_prefs]
            
            # Get allergies
            allergies = db.query(UserAllergy).filter_by(user_id=user_id).all()
            profile_data['allergies'] = [a.allergy for a in allergies]
            
            # Get favorite cuisines
            cuisines = db.query(UserFavoriteCuisine).filter_by(user_id=user_id).all()
            profile_data['favorite_cuisines'] = [c.cuisine for c in cuisines]
            
            # Get disliked ingredients
            disliked = db.query(UserDislikedIngredient).filter_by(user_id=user_id).all()
            profile_data['disliked_foods'] = [d.ingredient for d in disliked]
            
            return profile_data
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Get user profile error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user profile: {str(e)}"
        )


# ==================== Onboarding Endpoints ====================




@app.post("/api/onboarding/stage1",
          tags=["Onboarding"],
          summary="Save Stage 1 - Goals and General Health")
async def save_onboarding_stage1(request: OnboardingStage1Request):
    """Save user health goals, metrics, and activity level"""
    try:
        from database import SessionLocal
        from models_db import UserHealthProfile, UserHealthCondition
        
        db = SessionLocal()
        try:
            # Get or create health profile
            profile = db.query(UserHealthProfile).filter_by(user_id=request.user_id).first()
            if not profile:
                profile = UserHealthProfile(user_id=request.user_id)
                db.add(profile)
            
            # Update stage 1 data
            profile.health_goal = request.health_goal
            profile.current_weight = request.current_weight
            profile.target_weight = request.target_weight
            profile.height = request.height
            profile.activity_level = request.activity_level
            
            # Save health conditions
            if request.health_conditions:
                # Remove existing conditions
                db.query(UserHealthCondition).filter_by(user_id=request.user_id).delete()
                
                # Add new conditions
                for condition in request.health_conditions:
                    health_condition = UserHealthCondition(
                        user_id=request.user_id,
                        condition=condition
                    )
                    db.add(health_condition)
            
            db.commit()
            db.refresh(profile)
            
            return {
                "success": True,
                "message": "Stage 1 data saved successfully",
                "profile_id": profile.id
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Stage 1 save error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save stage 1 data: {str(e)}"
        )


@app.post("/api/onboarding/stage2",
          tags=["Onboarding"],
          summary="Save Stage 2 - Dietary Preferences")
async def save_onboarding_stage2(request: OnboardingStage2Request):
    """Save user dietary styles, allergies, and cuisine preferences"""
    try:
        from database import SessionLocal
        from models_db import UserDietaryPreference, UserAllergy, UserFavoriteCuisine, UserDislikedIngredient
        
        db = SessionLocal()
        try:
            # Save dietary styles
            if request.dietary_styles:
                db.query(UserDietaryPreference).filter_by(user_id=request.user_id).delete()
                for style in request.dietary_styles:
                    pref = UserDietaryPreference(user_id=request.user_id, preference=style)
                    db.add(pref)
            
            # Save allergies
            if request.allergies:
                db.query(UserAllergy).filter_by(user_id=request.user_id).delete()
                for allergy in request.allergies:
                    allergy_entry = UserAllergy(user_id=request.user_id, allergy=allergy)
                    db.add(allergy_entry)
            
            # Save favorite cuisines
            if request.favorite_cuisines:
                db.query(UserFavoriteCuisine).filter_by(user_id=request.user_id).delete()
                for cuisine in request.favorite_cuisines:
                    cuisine_entry = UserFavoriteCuisine(user_id=request.user_id, cuisine=cuisine)
                    db.add(cuisine_entry)
            
            # Save disliked foods
            if request.disliked_foods:
                db.query(UserDislikedIngredient).filter_by(user_id=request.user_id).delete()
                for food in request.disliked_foods:
                    disliked = UserDislikedIngredient(user_id=request.user_id, ingredient=food)
                    db.add(disliked)
            
            db.commit()
            
            return {
                "success": True,
                "message": "Stage 2 data saved successfully"
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Stage 2 save error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save stage 2 data: {str(e)}"
        )


@app.post("/api/onboarding/stage3",
          tags=["Onboarding"],
          summary="Save Stage 3 - Lifestyle Habits")
async def save_onboarding_stage3(request: OnboardingStage3Request):
    """Save user meal frequency, cooking habits, and time constraints"""
    try:
        from database import SessionLocal
        from models_db import UserHealthProfile
        
        db = SessionLocal()
        try:
            # Get health profile
            profile = db.query(UserHealthProfile).filter_by(user_id=request.user_id).first()
            if not profile:
                profile = UserHealthProfile(user_id=request.user_id)
                db.add(profile)
            
            # Update stage 3 data
            profile.meal_frequency = request.meal_frequency
            profile.cooking_frequency = request.cooking_frequency
            profile.time_constraints = request.time_constraints
            profile.hydration_level = request.hydration_level
            
            db.commit()
            db.refresh(profile)
            
            return {
                "success": True,
                "message": "Stage 3 data saved successfully",
                "profile_id": profile.id
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Stage 3 save error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save stage 3 data: {str(e)}"
        )


@app.post("/api/onboarding/complete",
          tags=["Onboarding"],
          summary="Mark onboarding as complete")
async def complete_onboarding(request: OnboardingCompleteRequest):
    """Mark user onboarding as completed"""
    try:
        from database import SessionLocal
        from models_db import UserHealthProfile
        from datetime import datetime
        
        db = SessionLocal()
        try:
            # Get health profile
            profile = db.query(UserHealthProfile).filter_by(user_id=request.user_id).first()
            if not profile:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User profile not found. Please complete all stages first."
                )
            
            # Mark as complete
            profile.onboarding_completed = True
            profile.onboarding_completed_at = datetime.now()
            
            db.commit()
            db.refresh(profile)
            
            return {
                "success": True,
                "message": "Onboarding completed successfully",
                "onboarding_completed_at": profile.onboarding_completed_at.isoformat()
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Complete onboarding error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete onboarding: {str(e)}"
        )


@app.get('/api/foods', response_model=FoodListResponse, tags=['Food'], summary='Get list of available foods')

def get_foods():
    """
    Return a list of food items available in the app.
    """
    return FoodListResponse(foods=sample_foods)


@app.get("/items", tags=["Food"], summary="Get list of items with filters")
def get_items(
    q: Optional[str] = Query(None, description="Search query"),
    cuisine: Optional[str] = Query(None, description="Cuisine filter (comma-separated)"),
    dietary_tag: Optional[str] = Query(None, description="Dietary tag filter (comma-separated)")
):
    """
    Get a list of food items with optional filtering.
    """
    loader = get_data_loader()
    _, items, _ = loader.load_all_data()

    # Apply filters
    if q:
        query = q.lower()
        items = [
            item for item in items 
            if query in item['name'].lower() or 
               query in item['restaurant'].lower() or 
               (item.get('cuisine') and query in item['cuisine'].lower())
        ]

    if cuisine:
        cuisines = [c.lower() for c in cuisine.split(',') if c]
        if cuisines:
            items = [
                item for item in items 
                if item.get('cuisine') and item['cuisine'].lower() in cuisines
            ]

    if dietary_tag:
        tags = [t.lower() for t in dietary_tag.split(',') if t]
        if tags:
            items = [
                item for item in items 
                if any(tag in [d.lower() for d in item.get('dietary_tags', [])] for tag in tags)
            ]

    return {"items": items}


# ==================== Payment & Billing Endpoints ====================

@app.get("/api/payments/balance",
         tags=["Payments"],
         summary="Get user account balance")
async def get_account_balance(authorization: str = Header(None)):
    """Get current account balance for authenticated user"""
    try:
        # Extract user from JWT token (simplified - in production, use proper JWT validation)
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        # Mock user extraction - replace with actual JWT decode
        user_id = "user_001"  # In production: extract from JWT token
        
        # Get balance from database (mock implementation)
        from database import SessionLocal
        from models_db import AccountBalance
        
        db = SessionLocal()
        try:
            balance_obj = db.query(AccountBalance).filter(AccountBalance.user_id == user_id).first()
            if not balance_obj:
                # Create initial balance record
                balance_obj = AccountBalance(user_id=user_id, balance=0.0)
                db.add(balance_obj)
                db.commit()
                db.refresh(balance_obj)
            
            return {
                "user_id": user_id,
                "balance": balance_obj.balance,
                "currency": "NGN",
                "updated_at": balance_obj.updated_at.isoformat() if balance_obj.updated_at else None
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get balance error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get balance")


@app.post("/api/payments/fund-account",
          tags=["Payments"],
          summary="Initiate account funding")
async def fund_account(
    amount: float = Body(..., ge=100, le=1000000),
    authorization: str = Header(None)
):
    """
    Initiate account funding via bank transfer
    Returns bank details and reference number
    """
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"  # Extract from JWT in production
        
        from database import SessionLocal
        from models_db import Transaction
        import uuid
        
        # Generate unique reference
        reference = f"NUTRI{uuid.uuid4().hex[:10].upper()}"
        transaction_id = f"txn_{uuid.uuid4().hex}"
        
        db = SessionLocal()
        try:
            # Create pending transaction
            transaction = Transaction(
                transaction_id=transaction_id,
                user_id=user_id,
                amount=amount,
                transaction_type="fund_account",
                status="pending",
                payment_method="bank_transfer",
                reference=reference,
                description=f"Account funding of ₦{amount:,.2f}"
            )
            db.add(transaction)
            db.commit()
            db.refresh(transaction)
            
            # Bank details for transfer
            bank_details = {
                "bank_name": "First Bank of Nigeria",
                "account_number": "1234567890",
                "account_name": "NutriDine Limited",
                "reference": reference,
                "amount": amount
            }
            
            return {
                "transaction_id": transaction_id,
                "reference": reference,
                "amount": amount,
                "status": "pending",
                "bank_details": bank_details,
                "instructions": f"Transfer ₦{amount:,.2f} to the account above using reference: {reference}. Your account will be credited automatically within 10 minutes."
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fund account error: {e}")
        raise HTTPException(status_code=500, detail="Failed to initiate funding")


@app.get("/api/payments/transactions",
         tags=["Payments"],
         summary="Get transaction history")
async def get_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    authorization: str = Header(None)
):
    """Get user's transaction history with pagination"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"
        
        from database import SessionLocal
        from models_db import Transaction
        
        db = SessionLocal()
        try:
            transactions = db.query(Transaction).filter(
                Transaction.user_id == user_id
            ).order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()
            
            total = db.query(Transaction).filter(Transaction.user_id == user_id).count()
            
            return {
                "transactions": [
                    {
                        "transaction_id": t.transaction_id,
                        "amount": t.amount,
                        "type": t.transaction_type,
                        "status": t.status,
                        "payment_method": t.payment_method,
                        "reference": t.reference,
                        "description": t.description,
                        "created_at": t.created_at.isoformat() if t.created_at else None
                    } for t in transactions
                ],
                "total": total,
                "skip": skip,
                "limit": limit
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get transactions error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get transactions")


# ==================== Order Management Endpoints ====================

@app.post("/api/orders",
          tags=["Orders"],
          summary="Create new order")
async def create_order(
    restaurant_id: str = Body(...),
    items: List[Dict[str, Any]] = Body(...),
    delivery_address: Optional[str] = Body(None),
    notes: Optional[str] = Body(None),
    authorization: str = Header(None)
):
    """Create new order and deduct from account balance"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"
        
        from database import SessionLocal
        from models_db import Order, OrderItem, AccountBalance, Transaction
        import uuid
        
        db = SessionLocal()
        try:
            # Calculate total
            total_amount = sum(item['price'] * item['quantity'] for item in items)
            
            # Check balance
            balance_obj = db.query(AccountBalance).filter(AccountBalance.user_id == user_id).first()
            if not balance_obj or balance_obj.balance < total_amount:
                raise HTTPException(status_code=400, detail="Insufficient balance")
            
            # Create order
            order_id = f"order_{uuid.uuid4().hex}"
            order = Order(
                order_id=order_id,
                user_id=user_id,
                restaurant_id=restaurant_id,
                total_amount=total_amount,
                status="pending",
                delivery_address=delivery_address,
                notes=notes
            )
            db.add(order)
            
            # Add order items
            for item in items:
                order_item = OrderItem(
                    order_id=order_id,
                    item_id=item['item_id'],
                    quantity=item['quantity'],
                    price=item['price'],
                    subtotal=item['price'] * item['quantity']
                )
                db.add(order_item)
            
            # Deduct balance
            balance_obj.balance -= total_amount
            
            # Create transaction record
            transaction = Transaction(
                transaction_id=f"txn_{uuid.uuid4().hex}",
                user_id=user_id,
                amount=-total_amount,
                transaction_type="order_payment",
                status="completed",
                payment_method="wallet",
                description=f"Payment for order {order_id}"
            )
            db.add(transaction)
            
            db.commit()
            db.refresh(order)
            
            return {
                "order_id": order_id,
                "status": "pending",
                "total_amount": total_amount,
                "message": "Order placed successfully"
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create order error: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create order")


@app.get("/api/orders",
         tags=["Orders"],
         summary="Get order history")
async def get_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    authorization: str = Header(None)
):
    """Get user's order history"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"
        
        from database import SessionLocal
        from models_db import Order
        
        db = SessionLocal()
        try:
            orders = db.query(Order).filter(
                Order.user_id == user_id
            ).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
            
            total = db.query(Order).filter(Order.user_id == user_id).count()
            
            return {
                "orders": [
                    {
                        "order_id": o.order_id,
                        "restaurant_id": o.restaurant_id,
                        "total_amount": o.total_amount,
                        "status": o.status,
                        "delivery_address": o.delivery_address,
                        "created_at": o.created_at.isoformat() if o.created_at else None
                    } for o in orders
                ],
                "total": total
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get orders error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get orders")


@app.get("/api/orders/{order_id}",
         tags=["Orders"],
         summary="Get order details")
async def get_order_details(
    order_id: str,
    authorization: str = Header(None)
):
    """Get detailed information about a specific order"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        from database import SessionLocal
        from models_db import Order, OrderItem
        
        db = SessionLocal()
        try:
            order = db.query(Order).filter(Order.order_id == order_id).first()
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            
            order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
            
            return {
                "order_id": order.order_id,
                "restaurant_id": order.restaurant_id,
                "total_amount": order.total_amount,
                "status": order.status,
                "delivery_address": order.delivery_address,
                "notes": order.notes,
                "items": [
                    {
                        "item_id": item.item_id,
                        "quantity": item.quantity,
                        "price": item.price,
                        "subtotal": item.subtotal
                    } for item in order_items
                ],
                "created_at": order.created_at.isoformat() if order.created_at else None
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get order details error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get order details")


# ==================== Analytics Endpoints ====================

@app.get("/api/analytics/nutrition-summary",
         tags=["Analytics"],
         summary="Get nutrition summary")
async def get_nutrition_summary(
    period: str = Query("daily", pattern="^(daily|weekly|monthly)$"),
    authorization: str = Header(None)
):
    """Get nutrition summary for specified period"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"
        
        from database import SessionLocal
        from models_db import NutritionLog
        from datetime import datetime, timedelta
        from sqlalchemy import func
        
        db = SessionLocal()
        try:
            # Calculate date range
            now = datetime.now()
            if period == "daily":
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            elif period == "weekly":
                start_date = now - timedelta(days=7)
            else:  # monthly
                start_date = now - timedelta(days=30)
            
            # Get nutrition logs
            logs = db.query(NutritionLog).filter(
                NutritionLog.user_id == user_id,
                NutritionLog.date >= start_date
            ).all()
            
            # Calculate totals
            total_calories = sum(log.calories for log in logs)
            total_protein = sum(log.protein for log in logs)
            total_carbs = sum(log.carbs for log in logs)
            total_fat = sum(log.fat for log in logs)
            
            return {
                "period": period,
                "start_date": start_date.isoformat(),
                "end_date": now.isoformat(),
                "summary": {
                    "calories": total_calories,
                    "protein": total_protein,
                    "carbs": total_carbs,
                    "fat": total_fat
                },
                "daily_average": {
                    "calories": total_calories / max(1, (now - start_date).days),
                    "protein": total_protein / max(1, (now - start_date).days),
                    "carbs": total_carbs / max(1, (now - start_date).days),
                    "fat": total_fat / max(1, (now - start_date).days)
                }
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get nutrition summary error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get nutrition summary")


@app.get("/api/analytics/goals",
         tags=["Analytics"],
         summary="Get user health goals")
async def get_health_goals(authorization: str = Header(None)):
    """Get all health goals for user"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_id = "user_001"
        
        from database import SessionLocal
        from models_db import HealthGoal
        
        db = SessionLocal()
        try:
            goals = db.query(HealthGoal).filter(HealthGoal.user_id == user_id).all()
            
            return {
                "goals": [
                    {
                        "id": g.id,
                        "goal_type": g.goal_type,
                        "target_value": g.target_value,
                        "current_value": g.current_value,
                        "status": g.status,
                        "progress": ((g.current_value / g.target_value * 100) if g.target_value else 0),
                        "start_date": g.start_date.isoformat() if g.start_date else None,
                        "target_date": g.target_date.isoformat() if g.target_date else None
                    } for g in goals
                ]
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get health goals error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get health goals")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
