"""
Restaurant Analyzer Module
Analyzes user profiles and recommends restaurants based on:
- Location and user address
- Time of day and day of week
- User dietary preferences and health needs
- AI Health Advisor recommendations

Integrates with AI-Health-Advisor for nutrition-aware recommendations.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
import math


# Add AI-Health-Advisor to path for imports
AI_ADVISOR_PATH = Path(__file__).parent / "AI-Health-Advisor" / "Code"
if str(AI_ADVISOR_PATH) not in sys.path:
    sys.path.insert(0, str(AI_ADVISOR_PATH))


@dataclass
class LocationQuery:
    """User location query for restaurant recommendations"""
    latitude: float = 9.0765  # Default: Abuja
    longitude: float = 7.3986
    neighborhood: Optional[str] = None
    max_distance_km: float = 10.0


@dataclass
class TimeContext:
    """Time context for cuisine recommendations"""
    hour: int = field(default_factory=lambda: datetime.now().hour)
    day_of_week: str = field(default_factory=lambda: datetime.now().strftime("%A").lower())
    
    @property
    def meal_type(self) -> str:
        """Determine meal type based on time"""
        if 5 <= self.hour < 11:
            return "breakfast"
        elif 11 <= self.hour < 15:
            return "lunch"
        elif 15 <= self.hour < 18:
            return "snack"
        elif 18 <= self.hour < 22:
            return "dinner"
        else:
            return "late-night"

    @property
    def is_weekend(self) -> bool:
        return self.day_of_week in ["saturday", "sunday"]


class RestaurantAnalyzer:
    """
    Main analyzer combining health advice with restaurant recommendations.
    
    Features:
    - Location-based restaurant filtering
    - Time/day-based cuisine suggestions
    - User health profile integration
    - Allergen and dietary restriction checking
    """
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path(__file__).parent / "data"
        
        # Load data
        self.users = self._load_json("users.json")
        self.restaurants = self._load_json("restaurants.json")
        self.user_preferences = self._load_json("user_preferences.json")
        
        # Build lookup indices
        self.users_by_id = {u["user_id"]: u for u in self.users}
        self.preferences_by_id = {p["user_id"]: p for p in self.user_preferences}
        
        # Meal type to cuisine mapping
        self.meal_cuisine_map = {
            "breakfast": {
                "preferred": ["Nigerian", "American", "British"],
                "categories": ["Snack", "Bowl", "Side Dish"],
                "keywords": ["akara", "egg", "pancake", "bread", "tea", "coffee"]
            },
            "lunch": {
                "preferred": ["Nigerian", "African", "Mediterranean", "Indian"],
                "categories": ["Rice", "Soup", "Curry", "Bowl", "Salad"],
                "keywords": ["rice", "soup", "salad", "sandwich"]
            },
            "dinner": {
                "preferred": ["Nigerian", "Italian", "Japanese", "Indian", "Korean"],
                "categories": ["Soup", "Curry", "Steak", "Fish", "Grilled"],
                "keywords": ["dinner", "main", "protein"]
            },
            "snack": {
                "preferred": ["Nigerian", "Thai", "Mexican"],
                "categories": ["Snack", "Side Dish", "Wrap", "Tacos"],
                "keywords": ["snack", "light", "small"]
            },
            "late-night": {
                "preferred": ["American", "Mexican", "Korean"],
                "categories": ["Burger", "Tacos", "Pizza", "Noodles"],
                "keywords": ["quick", "fast", "comfort"]
            }
        }
        
        # Weekend special preferences
        self.weekend_boost = ["Grilled", "Steak", "Fish", "Sushi"]
        
        print(f"RestaurantAnalyzer initialized: {len(self.users)} users, {len(self.restaurants)} food items")
    
    def _load_json(self, filename: str) -> List[Dict]:
        """Load JSON data file"""
        filepath = self.data_dir / filename
        if not filepath.exists():
            print(f"Warning: {filepath} not found")
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates in km (Haversine formula)"""
        R = 6371  # Earth's radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile by ID"""
        return self.users_by_id.get(user_id)
    
    def get_user_restrictions(self, user_id: str) -> Dict[str, List[str]]:
        """Get user dietary restrictions and allergies"""
        user = self.get_user_profile(user_id)
        if not user:
            return {"allergies": [], "dietary_restrictions": [], "disliked": []}
        
        health_profile = user.get("health_profile", {})
        
        # Extract allergens
        allergies = []
        for allergy in health_profile.get("food_allergies", []):
            if isinstance(allergy, dict):
                allergies.append(allergy.get("allergen", "").lower())
                allergies.extend([t.lower() for t in allergy.get("specific_types", [])])
            else:
                allergies.append(str(allergy).lower())
        
        # Extract dietary restrictions
        restrictions = health_profile.get("dietary_preferences", [])
        
        # Get disliked ingredients
        disliked = [i.lower() for i in user.get("disliked_ingredients", [])]
        
        return {
            "allergies": list(set(allergies)),
            "dietary_restrictions": restrictions,
            "disliked": disliked
        }
    
    def filter_by_location(
        self, 
        items: List[Dict], 
        location: LocationQuery
    ) -> List[Dict]:
        """Filter food items by location/distance"""
        filtered = []
        
        for item in items:
            item_location = item.get("location", {})
            coords = item_location.get("coordinates", {})
            
            if not coords:
                # Include items without coordinates but in same neighborhood
                if location.neighborhood and item_location.get("neighborhood") == location.neighborhood:
                    item["distance_km"] = 0
                    filtered.append(item)
                continue
            
            distance = self._calculate_distance(
                location.latitude, location.longitude,
                coords.get("lat", 0), coords.get("lng", 0)
            )
            
            if distance <= location.max_distance_km:
                item["distance_km"] = round(distance, 2)
                filtered.append(item)
        
        # Sort by distance
        return sorted(filtered, key=lambda x: x.get("distance_km", 999))
    
    def filter_by_dietary(
        self, 
        items: List[Dict], 
        user_id: str
    ) -> Tuple[List[Dict], List[str]]:
        """
        Filter items based on user dietary restrictions
        Returns: (safe_items, warnings)
        """
        restrictions = self.get_user_restrictions(user_id)
        warnings = []
        safe_items = []
        
        for item in items:
            ingredients = [i.lower() for i in item.get("ingredients", [])]
            dietary_tags = [t.lower() for t in item.get("dietary_tags", [])]
            
            # Check allergies
            allergen_found = False
            for allergen in restrictions["allergies"]:
                if any(allergen in ing for ing in ingredients):
                    allergen_found = True
                    warnings.append(f"Skipped '{item.get('name')}' - contains {allergen}")
                    break
            
            if allergen_found:
                continue
            
            # Check disliked ingredients
            disliked_found = False
            for disliked in restrictions["disliked"]:
                if any(disliked in ing for ing in ingredients):
                    disliked_found = True
                    warnings.append(f"'{item.get('name')}' contains disliked ingredient: {disliked}")
                    break
            
            if disliked_found:
                continue
            
            # Check dietary preferences match
            user_diets = [d.lower() for d in restrictions["dietary_restrictions"]]
            if user_diets:
                # For strict diets like vegan/vegetarian, item must have the tag
                strict_diets = ["vegan", "vegetarian"]
                for diet in user_diets:
                    if any(sd in diet for sd in strict_diets):
                        if not any(sd in tag for sd in strict_diets for tag in dietary_tags):
                            continue  # Skip non-veg items for vegetarians
            
            safe_items.append(item)
        
        return safe_items, warnings
    
    def score_by_time(
        self, 
        items: List[Dict], 
        time_context: TimeContext
    ) -> List[Dict]:
        """Score items based on time of day and day of week"""
        meal_prefs = self.meal_cuisine_map.get(time_context.meal_type, {})
        preferred_cuisines = meal_prefs.get("preferred", [])
        preferred_categories = meal_prefs.get("categories", [])
        
        for item in items:
            score = 0
            
            # Cuisine match
            if item.get("cuisine") in preferred_cuisines:
                score += 30
            
            # Category match
            if item.get("category") in preferred_categories:
                score += 20
            
            # Weekend boost
            if time_context.is_weekend:
                if item.get("category") in self.weekend_boost:
                    score += 15
            
            # Time-appropriate portions
            nutrition = item.get("nutrition", {})
            calories = nutrition.get("calories", 0)
            
            if time_context.meal_type == "breakfast" and calories < 500:
                score += 10
            elif time_context.meal_type == "dinner" and calories >= 400:
                score += 10
            elif time_context.meal_type == "snack" and calories < 400:
                score += 10
            
            item["time_score"] = score
        
        return sorted(items, key=lambda x: x.get("time_score", 0), reverse=True)
    
    def recommend_restaurants(
        self,
        user_id: str,
        location: Optional[LocationQuery] = None,
        top_n: int = 10
    ) -> Dict[str, Any]:
        """
        Recommend restaurants based on user profile and location.
        
        Returns:
            Dict with recommendations and metadata
        """
        user = self.get_user_profile(user_id)
        if not user:
            return {"error": f"User {user_id} not found", "recommendations": []}
        
        # Start with all items
        items = self.restaurants.copy()
        
        # Apply location filter if provided
        if location:
            items = self.filter_by_location(items, location)
        
        # Filter by dietary restrictions
        safe_items, warnings = self.filter_by_dietary(items, user_id)
        
        # Score by current time
        time_ctx = TimeContext()
        scored_items = self.score_by_time(safe_items, time_ctx)
        
        # Get unique restaurants from top items
        seen_restaurants = set()
        recommendations = []
        
        for item in scored_items:
            restaurant = item.get("restaurant")
            if restaurant not in seen_restaurants:
                seen_restaurants.add(restaurant)
                recommendations.append({
                    "restaurant": restaurant,
                    "sample_item": item.get("name"),
                    "cuisine": item.get("cuisine"),
                    "location": item.get("location", {}),
                    "distance_km": item.get("distance_km"),
                    "time_score": item.get("time_score", 0),
                    "category": item.get("category")
                })
            
            if len(recommendations) >= top_n:
                break
        
        return {
            "user_id": user_id,
            "user_name": f"{user.get('first_name', '')} {user.get('last_name', '')}".strip(),
            "meal_type": time_ctx.meal_type,
            "day": time_ctx.day_of_week,
            "recommendations": recommendations,
            "total_options": len(safe_items),
            "warnings": warnings[:5] if warnings else []
        }
    
    def recommend_cuisine_by_time(
        self,
        user_id: str,
        time_override: Optional[int] = None,
        day_override: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Recommend cuisines based on time of day and day of week.
        
        Args:
            user_id: User ID
            time_override: Optional hour (0-23) to override current time
            day_override: Optional day name to override (e.g., "saturday")
        
        Returns:
            Dict with cuisine recommendations
        """
        user = self.get_user_profile(user_id)
        if not user:
            return {"error": f"User {user_id} not found", "cuisines": []}
        
        # Create time context
        time_ctx = TimeContext()
        if time_override is not None:
            time_ctx.hour = time_override
        if day_override:
            time_ctx.day_of_week = day_override.lower()
        
        # Get user's regional cuisines
        user_location = user.get("location", {})
        user_cuisines = user_location.get("regional_cuisines", [])
        
        # Get preferences
        prefs = self.preferences_by_id.get(user_id, {})
        cuisine_prefs = prefs.get("cuisine_preferences", {})
        liked = cuisine_prefs.get("liked_cuisines", [])
        
        # Get meal-appropriate cuisines
        meal_prefs = self.meal_cuisine_map.get(time_ctx.meal_type, {})
        time_cuisines = meal_prefs.get("preferred", [])
        
        # Combine and rank
        cuisine_scores = {}
        
        # User's regional cuisines get highest priority
        for c in user_cuisines:
            cuisine_scores[c] = cuisine_scores.get(c, 0) + 40
        
        # Liked cuisines
        for c in liked:
            cuisine_scores[c] = cuisine_scores.get(c, 0) + 30
        
        # Time-appropriate
        for c in time_cuisines:
            cuisine_scores[c] = cuisine_scores.get(c, 0) + 20
        
        # Weekend special
        if time_ctx.is_weekend:
            for c in ["Grilled", "Steakhouse", "Japanese"]:
                cuisine_scores[c] = cuisine_scores.get(c, 0) + 10
        
        # Sort by score
        ranked_cuisines = sorted(
            cuisine_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return {
            "user_id": user_id,
            "meal_type": time_ctx.meal_type,
            "day": time_ctx.day_of_week,
            "is_weekend": time_ctx.is_weekend,
            "recommended_cuisines": [
                {"cuisine": c, "score": s} 
                for c, s in ranked_cuisines[:8]
            ],
            "user_regional_cuisines": user_cuisines
        }
    
    def analyze_menu_for_user(
        self,
        restaurant_name: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Analyze a restaurant's menu for a specific user's health needs.
        
        Returns items categorized as:
        - safe: No allergens or restrictions
        - caution: Contains disliked ingredients
        - avoid: Contains allergens
        """
        user = self.get_user_profile(user_id)
        if not user:
            return {"error": f"User {user_id} not found"}
        
        restrictions = self.get_user_restrictions(user_id)
        
        # Get all items from this restaurant
        menu_items = [
            item for item in self.restaurants 
            if item.get("restaurant", "").lower() == restaurant_name.lower()
        ]
        
        if not menu_items:
            return {"error": f"Restaurant '{restaurant_name}' not found", "items": []}
        
        safe = []
        caution = []
        avoid = []
        
        for item in menu_items:
            ingredients = [i.lower() for i in item.get("ingredients", [])]
            
            # Check allergens
            found_allergens = []
            for allergen in restrictions["allergies"]:
                if any(allergen in ing for ing in ingredients):
                    found_allergens.append(allergen)
            
            if found_allergens:
                item["reason"] = f"Contains: {', '.join(found_allergens)}"
                avoid.append(item)
                continue
            
            # Check disliked
            found_disliked = []
            for disliked in restrictions["disliked"]:
                if any(disliked in ing for ing in ingredients):
                    found_disliked.append(disliked)
            
            if found_disliked:
                item["reason"] = f"Contains disliked: {', '.join(found_disliked)}"
                caution.append(item)
                continue
            
            safe.append(item)
        
        # Get health goals for recommendations
        health_profile = user.get("health_profile", {})
        health_goals = health_profile.get("health_goals", [])
        
        return {
            "restaurant": restaurant_name,
            "user_id": user_id,
            "user_name": f"{user.get('first_name', '')} {user.get('last_name', '')}".strip(),
            "health_goals": health_goals,
            "analysis": {
                "safe": [{"name": i["name"], "category": i["category"]} for i in safe],
                "caution": [{"name": i["name"], "reason": i["reason"]} for i in caution],
                "avoid": [{"name": i["name"], "reason": i["reason"]} for i in avoid]
            },
            "summary": {
                "total_items": len(menu_items),
                "safe_count": len(safe),
                "caution_count": len(caution),
                "avoid_count": len(avoid)
            }
        }


# Example usage and testing
if __name__ == "__main__":
    analyzer = RestaurantAnalyzer()
    
    print("\n" + "=" * 60)
    print("RESTAURANT ANALYZER TEST")
    print("=" * 60)
    
    # Test with a sample user
    test_user = "ND-001"
    
    # 1. Restaurant recommendations
    print(f"\n1. Restaurant recommendations for {test_user}:")
    location = LocationQuery(
        latitude=9.0765,
        longitude=7.3986,
        neighborhood="Wuse",
        max_distance_km=10
    )
    recs = analyzer.recommend_restaurants(test_user, location, top_n=5)
    print(f"   Meal type: {recs.get('meal_type')}")
    print(f"   Found {len(recs.get('recommendations', []))} restaurants")
    for r in recs.get("recommendations", [])[:3]:
        print(f"   - {r['restaurant']} ({r['cuisine']}) - {r.get('distance_km', 'N/A')} km")
    
    # 2. Cuisine by time
    print(f"\n2. Cuisine recommendations by time for {test_user}:")
    cuisines = analyzer.recommend_cuisine_by_time(test_user)
    print(f"   Time: {cuisines.get('meal_type')} on {cuisines.get('day')}")
    for c in cuisines.get("recommended_cuisines", [])[:5]:
        print(f"   - {c['cuisine']} (score: {c['score']})")
    
    # 3. Menu analysis
    print(f"\n3. Menu analysis for 'Mama Put Kitchen':")
    analysis = analyzer.analyze_menu_for_user("Mama Put Kitchen", test_user)
    if "error" not in analysis:
        summary = analysis.get("summary", {})
        print(f"   Safe items: {summary.get('safe_count', 0)}")
        print(f"   Caution items: {summary.get('caution_count', 0)}")
        print(f"   Avoid items: {summary.get('avoid_count', 0)}")
    else:
        print(f"   {analysis.get('error')}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
