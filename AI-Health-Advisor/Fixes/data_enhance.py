"""
Nigerian Dietary RAG System - User Data Enhancement & Database Split
This script transforms raw user data into an optimized, production-ready format
with calculated nutritional needs, enhanced allergy information, and proper database structure.
"""

import json
from datetime import datetime
from typing import Dict, List, Any
import math

# ============================================================================
# NUTRITIONAL CALCULATION UTILITIES
# ============================================================================

def calculate_bmi(weight_kg: float, height_cm: float) -> Dict[str, Any]:
    """Calculate BMI and category"""
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"
    
    return {
        "value": round(bmi, 1),
        "category": category
    }


def calculate_bmr(age: int, gender: str, weight_kg: float, height_cm: float) -> int:
    """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
    if gender.lower() == "male":
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:  # female
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    
    return int(bmr)


def estimate_activity_multiplier(health_goals: List[str]) -> float:
    """Estimate activity level based on health goals"""
    # Build muscle or high activity goals → higher multiplier
    active_keywords = ["build muscle", "strength", "energy", "wellness"]
    
    if any(keyword in " ".join(health_goals).lower() for keyword in active_keywords):
        return 1.55  # Moderate to active
    else:
        return 1.375  # Lightly active (default for most people)


def calculate_calorie_target(bmr: int, activity_multiplier: float, 
                             health_goals: List[str], bmi_category: str) -> int:
    """Calculate target calories based on goals"""
    tdee = bmr * activity_multiplier
    
    goals_lower = " ".join(health_goals).lower()
    
    # Weight loss goal
    if "weight loss" in goals_lower and bmi_category in ["Overweight", "Obese"]:
        return int(tdee - 500)  # 500 cal deficit for ~0.5kg/week loss
    
    # Muscle building goal
    elif "build muscle" in goals_lower or "strength" in goals_lower:
        return int(tdee + 200)  # Slight surplus for muscle gain
    
    # Maintenance
    else:
        return int(tdee)


def calculate_macros(target_calories: int, dietary_preferences: List[str], 
                    health_goals: List[str], weight_kg: float) -> Dict[str, Any]:
    """Calculate macronutrient targets based on diet type and goals"""
    prefs_lower = " ".join(dietary_preferences).lower()
    goals_lower = " ".join(health_goals).lower()
    
    # Keto diet
    if "keto" in prefs_lower:
        carb_pct = 0.05  # 5% carbs
        protein_pct = 0.25  # 25% protein
        fat_pct = 0.70  # 70% fat
    
    # Low-carb / Paleo
    elif "low-carb" in prefs_lower or "paleo" in prefs_lower:
        carb_pct = 0.20  # 20% carbs
        protein_pct = 0.30  # 30% protein
        fat_pct = 0.50  # 50% fat
    
    # High-protein (muscle building)
    elif "high-protein" in prefs_lower or "build muscle" in goals_lower:
        carb_pct = 0.35  # 35% carbs
        protein_pct = 0.35  # 35% protein (high)
        fat_pct = 0.30  # 30% fat
    
    # Mediterranean
    elif "mediterranean" in prefs_lower:
        carb_pct = 0.40  # 40% carbs
        protein_pct = 0.25  # 25% protein
        fat_pct = 0.35  # 35% fat (healthy fats)
    
    # Vegetarian/Vegan
    elif "vegetarian" in prefs_lower or "vegan" in prefs_lower:
        carb_pct = 0.50  # 50% carbs (plant-based)
        protein_pct = 0.20  # 20% protein
        fat_pct = 0.30  # 30% fat
    
    # Default balanced
    else:
        carb_pct = 0.40
        protein_pct = 0.30
        fat_pct = 0.30
    
    # Calculate grams (4 cal/g for carbs and protein, 9 cal/g for fat)
    carbs_g = int((target_calories * carb_pct) / 4)
    protein_g = int((target_calories * protein_pct) / 4)
    fat_g = int((target_calories * fat_pct) / 9)
    
    # Ensure minimum protein for muscle maintenance (1.6-2.2g per kg)
    if "build muscle" in goals_lower:
        min_protein = int(weight_kg * 2.0)  # 2g per kg for muscle building
        protein_g = max(protein_g, min_protein)
    else:
        min_protein = int(weight_kg * 1.2)  # 1.2g per kg minimum
        protein_g = max(protein_g, min_protein)
    
    return {
        "target_calories": target_calories,
        "protein_g": protein_g,
        "protein_percentage": int(protein_pct * 100),
        "carbs_g": carbs_g,
        "carbs_percentage": int(carb_pct * 100),
        "fat_g": fat_g,
        "fat_percentage": int(fat_pct * 100),
        "fiber_g_min": 25 if "female" in goals_lower else 30  # Minimum daily fiber
    }


def get_micronutrient_focus(health_goals: List[str], 
                            medical_conditions: List[str]) -> List[str]:
    """Identify key micronutrients based on health profile"""
    micronutrients = []
    
    all_conditions = " ".join(health_goals + medical_conditions).lower()
    
    if "joint pain" in all_conditions or "arthritis" in all_conditions:
        micronutrients.extend([
            "Vitamin D (bone and joint health)",
            "Omega-3 fatty acids (anti-inflammatory)",
            "Calcium (bone health)",
            "Vitamin C (collagen synthesis)"
        ])
    
    if "diabetes" in all_conditions:
        micronutrients.extend([
            "Chromium (blood sugar regulation)",
            "Magnesium (insulin sensitivity)",
            "Vitamin B12 (nerve health)"
        ])
    
    if "heart disease" in all_conditions or "cholesterol" in all_conditions:
        micronutrients.extend([
            "Omega-3 fatty acids (heart health)",
            "Potassium (blood pressure)",
            "Fiber (cholesterol management)",
            "Coenzyme Q10 (heart function)"
        ])
    
    if "muscle" in all_conditions or "strength" in all_conditions:
        micronutrients.extend([
            "Protein (muscle synthesis)",
            "Creatine (strength and power)",
            "Vitamin D (muscle function)",
            "Magnesium (muscle recovery)"
        ])
    
    if "energy" in all_conditions:
        micronutrients.extend([
            "Iron (oxygen transport)",
            "B-vitamins (energy metabolism)",
            "Magnesium (ATP production)"
        ])
    
    if "blood pressure" in all_conditions or "hypertension" in all_conditions:
        micronutrients.extend([
            "Potassium (blood pressure regulation)",
            "Magnesium (vascular health)",
            "Limit sodium (< 2300mg/day)"
        ])
    
    # Remove duplicates while preserving order
    seen = set()
    unique_micronutrients = []
    for nutrient in micronutrients:
        if nutrient not in seen:
            seen.add(nutrient)
            unique_micronutrients.append(nutrient)
    
    return unique_micronutrients[:6]  # Return top 6 most relevant


# ============================================================================
# ALLERGEN ENHANCEMENT
# ============================================================================

ALLERGEN_DATABASE = {
    "Nuts": {
        "severity": "high",
        "specific_types": ["peanuts", "tree nuts", "cashews", "almonds", "walnuts"],
        "alternative_names": ["groundnuts", "kuli-kuli (peanut-based)"],
        "hidden_sources": [
            "Groundnut oil",
            "Kuli-kuli (groundnut cake)",
            "Some soups with groundnut base",
            "Asian sauces (satay)"
        ],
        "safe_alternatives": ["Sunflower seeds", "Pumpkin seeds (egusi)"],
        "cross_contamination_risk": "high"
    },
    "Peanuts": {
        "severity": "high",
        "specific_types": ["peanuts", "groundnuts"],
        "alternative_names": ["groundnuts", "kuli-kuli"],
        "hidden_sources": [
            "Groundnut oil",
            "Kuli-kuli snacks",
            "Some Nigerian soups (groundnut soup)",
            "Mixed nuts",
            "Satay sauce"
        ],
        "safe_alternatives": ["Sunflower butter", "Tahini"],
        "cross_contamination_risk": "high"
    },
    "Dairy": {
        "severity": "moderate",
        "specific_types": ["milk", "cheese", "yogurt", "butter", "cream"],
        "alternative_names": ["milk products", "lactose"],
        "hidden_sources": [
            "Butter in pastries",
            "Milk in bread",
            "Powdered milk in soups",
            "Ghee (clarified butter)",
            "Some seasonings"
        ],
        "safe_alternatives": ["Coconut milk", "Almond milk", "Oat milk"],
        "cross_contamination_risk": "moderate"
    },
    "Gluten": {
        "severity": "moderate",
        "specific_types": ["wheat", "barley", "rye"],
        "alternative_names": ["wheat flour", "semolina"],
        "hidden_sources": [
            "Wheat flour in swallows (Amala)",
            "Bread and pastries",
            "Pasta",
            "Some seasonings and stock cubes",
            "Beer"
        ],
        "safe_alternatives": ["Rice flour", "Cassava flour", "Corn flour", "Yam flour"],
        "cross_contamination_risk": "high"
    },
    "Shellfish": {
        "severity": "high",
        "specific_types": ["shrimp", "crab", "lobster", "crayfish"],
        "alternative_names": ["prawns", "crayfish (ede)"],
        "hidden_sources": [
            "Dried crayfish in soups",
            "Seafood stock",
            "Some Asian seasonings",
            "Cross-contamination in seafood restaurants"
        ],
        "safe_alternatives": ["Fish", "Chicken", "Beef"],
        "cross_contamination_risk": "high"
    },
    "Eggs": {
        "severity": "moderate",
        "specific_types": ["chicken eggs", "duck eggs"],
        "alternative_names": [],
        "hidden_sources": [
            "Baked goods",
            "Moi-moi (egg optional)",
            "Mayonnaise",
            "Some pasta",
            "Akara (egg sometimes added)"
        ],
        "safe_alternatives": ["Flax eggs", "Chia eggs", "Applesauce (baking)"],
        "cross_contamination_risk": "low"
    },
    "Soy": {
        "severity": "moderate",
        "specific_types": ["soybeans", "soy sauce", "tofu", "edamame"],
        "alternative_names": ["soya"],
        "hidden_sources": [
            "Vegetable oil (may contain soy)",
            "Soy sauce in marinades",
            "Processed foods",
            "Some vegetarian meat substitutes"
        ],
        "safe_alternatives": ["Coconut aminos", "Chickpeas"],
        "cross_contamination_risk": "moderate"
    }
}


def enhance_allergen(allergen: str) -> Dict[str, Any]:
    """Enhance allergen information with details from database"""
    allergen_info = ALLERGEN_DATABASE.get(allergen, {
        "severity": "moderate",
        "specific_types": [allergen.lower()],
        "alternative_names": [],
        "hidden_sources": [],
        "safe_alternatives": [],
        "cross_contamination_risk": "moderate"
    })
    
    return {
        "allergen": allergen,
        "severity": allergen_info["severity"],
        "specific_types": allergen_info["specific_types"],
        "alternative_names": allergen_info["alternative_names"],
        "hidden_sources": allergen_info["hidden_sources"],
        "safe_alternatives": allergen_info["safe_alternatives"],
        "cross_contamination_risk": allergen_info["cross_contamination_risk"],
        "confirmed_date": "2024-01-01",  # Default date, should be updated by user
        "reaction_history": []  # To be filled as user logs reactions
    }


# ============================================================================
# DIETARY PREFERENCE MAPPING
# ============================================================================

DIETARY_PREFERENCE_DETAILS = {
    "Low-carb diets": {
        "carb_limit_g": 100,
        "description": "Restricts carbohydrates to promote fat burning",
        "allowed_foods": ["Meat", "Fish", "Eggs", "Non-starchy vegetables", "Healthy fats"],
        "foods_to_limit": ["Swallows", "Rice", "Bread", "Pasta", "Sugary foods"]
    },
    "Keto": {
        "carb_limit_g": 50,
        "description": "Very low-carb, high-fat diet for ketosis",
        "allowed_foods": ["Fatty meats", "Fish", "Eggs", "Leafy greens", "Nuts", "Oils"],
        "foods_to_limit": ["All grains", "Most fruits", "Legumes", "Sugar", "Starchy vegetables"]
    },
    "High-protein diets": {
        "protein_target_multiplier": 2.0,  # grams per kg body weight
        "description": "Emphasizes protein for muscle building and satiety",
        "allowed_foods": ["Lean meats", "Fish", "Eggs", "Dairy", "Legumes", "Protein supplements"],
        "foods_to_limit": []
    },
    "Vegetarian lifestyles": {
        "excludes": ["Meat", "Poultry", "Fish"],
        "description": "Plant-based diet with dairy and eggs",
        "allowed_foods": ["Vegetables", "Fruits", "Grains", "Legumes", "Dairy", "Eggs"],
        "foods_to_limit": []
    },
    "Vegan diets": {
        "excludes": ["Meat", "Poultry", "Fish", "Dairy", "Eggs", "Honey"],
        "description": "Strictly plant-based diet",
        "allowed_foods": ["Vegetables", "Fruits", "Grains", "Legumes", "Nuts", "Seeds"],
        "foods_to_limit": []
    },
    "Paleo diets": {
        "excludes": ["Grains", "Legumes", "Dairy", "Processed foods"],
        "description": "Based on presumed ancient human diet",
        "allowed_foods": ["Meat", "Fish", "Vegetables", "Fruits", "Nuts", "Seeds"],
        "foods_to_limit": []
    },
    "Mediterranean diets": {
        "description": "Heart-healthy diet with whole foods and healthy fats",
        "allowed_foods": ["Fish", "Olive oil", "Vegetables", "Fruits", "Whole grains", "Legumes"],
        "foods_to_limit": ["Red meat", "Processed foods"]
    },
    "Religious diets (Halal)": {
        "excludes": ["Pork", "Alcohol", "Non-halal meat"],
        "description": "Follows Islamic dietary laws",
        "allowed_foods": ["Halal meat", "Fish", "Vegetables", "Fruits", "Grains"],
        "foods_to_limit": []
    },
    "Low-sodium diets": {
        "sodium_limit_mg": 2000,
        "description": "Restricts sodium for blood pressure management",
        "allowed_foods": ["Fresh foods", "Unsalted preparations"],
        "foods_to_limit": ["Processed foods", "Stock cubes (use sparingly)", "Canned foods"]
    }
}


# ============================================================================
# REGIONAL CUISINE PREFERENCES
# ============================================================================

NIGERIAN_REGIONAL_CUISINES = {
    "Kaduna": ["Northern Nigerian", "Hausa cuisine", "Fulani cuisine"],
    "Kano": ["Northern Nigerian", "Hausa cuisine"],
    "Lagos": ["Yoruba cuisine", "Nigerian fusion", "International"],
    "Abuja": ["Pan-Nigerian", "International"],
    "Port Harcourt": ["South-South cuisine", "Ijaw cuisine", "Rivers cuisine"],
    "Ibadan": ["Yoruba cuisine", "Western Nigerian"],
    "Enugu": ["Igbo cuisine", "Eastern Nigerian"],
    "Benin City": ["Edo cuisine", "South-South cuisine"]
}


# ============================================================================
# MAIN ENHANCEMENT FUNCTION
# ============================================================================

def enhance_user_profile(user: Dict[str, Any]) -> Dict[str, Any]:
    """Transform raw user profile into enhanced, production-ready format"""
    
    health = user["health_profile"]
    
    # Calculate BMI
    bmi_data = calculate_bmi(health["weight_kg"], health["height_cm"])
    
    # Calculate BMR
    bmr = calculate_bmr(
        health["age"],
        health["gender"],
        health["weight_kg"],
        health["height_cm"]
    )
    
    # Estimate activity level
    activity_multiplier = estimate_activity_multiplier(health["health_goals"])
    
    # Calculate calorie target
    target_calories = calculate_calorie_target(
        bmr,
        activity_multiplier,
        health["health_goals"],
        bmi_data["category"]
    )
    
    # Calculate macros
    macros = calculate_macros(
        target_calories,
        health["dietary_preferences"],
        health["health_goals"],
        health["weight_kg"]
    )
    
    # Get micronutrient focus
    micronutrients = get_micronutrient_focus(
        health["health_goals"],
        health.get("medical_conditions", [])
    )
    
    # Enhance allergies
    enhanced_allergies = [
        enhance_allergen(allergen) 
        for allergen in health.get("food_allergies", [])
    ]
    
    # Get regional cuisine preferences
    regional_cuisines = NIGERIAN_REGIONAL_CUISINES.get(
        user["location"]["city"],
        ["Nigerian"]
    )
    
    # Build enhanced profile
    enhanced = {
        "user_id": user["user_id"],
        "first_name": user["first_name"],
        "last_name": user["last_name"],
        
        "location": {
            **user["location"],
            "timezone": "Africa/Lagos",
            "regional_cuisines": regional_cuisines
        },
        
        "health_profile": {
            "age": health["age"],
            "gender": health["gender"],
            "weight_kg": health["weight_kg"],
            "height_cm": health["height_cm"],
            "bmi": bmi_data["value"],
            "bmi_category": bmi_data["category"],
            
            "health_goals": health["health_goals"],
            "dietary_preferences": health["dietary_preferences"],
            "dietary_preference_details": {
                pref: DIETARY_PREFERENCE_DETAILS.get(pref, {})
                for pref in health["dietary_preferences"]
            },
            
            "food_allergies": enhanced_allergies,
            "food_intolerances": [],  # To be filled as user reports
            "medical_conditions": health.get("medical_conditions", []),
            "medications": [],  # To be filled by user
            
            "activity_level": "moderate" if activity_multiplier >= 1.5 else "light",
            
            "calculated_needs": {
                "bmr_calories": bmr,
                "tdee_calories": int(bmr * activity_multiplier),
                "target_calories": macros["target_calories"],
                "target_macros": {
                    "protein_g": macros["protein_g"],
                    "protein_percentage": macros["protein_percentage"],
                    "carbs_g": macros["carbs_g"],
                    "carbs_percentage": macros["carbs_percentage"],
                    "fat_g": macros["fat_g"],
                    "fat_percentage": macros["fat_percentage"],
                    "fiber_g_min": macros["fiber_g_min"]
                },
                "micronutrient_focus": micronutrients
            }
        },
        
        "dietary_restrictions": {
            "religious": [p for p in health["dietary_preferences"] if "Religious" in p or "Halal" in p],
            "ethical": [p for p in health["dietary_preferences"] if "Vegan" in p or "Vegetarian" in p],
            "lifestyle": [p for p in health["dietary_preferences"] if p not in ["Religious diets (Halal)"]],
            "temporary": []
        },
        
        "cuisine_preferences": {
            "regional_preference": regional_cuisines,
            "liked_cuisines": [],  # To be filled as user rates meals
            "disliked_cuisines": [],
            "never_tried": [],
            "willing_to_try_new": True,
            "spice_tolerance": "medium",  # Default, to be updated
            "texture_preferences": [],
            "flavor_preferences": []
        },
        
        "meal_history": {
            "recent_meals": [],
            "favorite_meals": [],
            "meals_to_avoid": []
        },
        
        
        "app_preferences": user["app_preferences"],
        
        "tracking_data": {
            "created_date": "2024-11-01T00:00:00Z",
            "last_activity": user["last_activity"],
            "last_profile_update": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_meals_logged": 0,
            "total_recommendations_received": 0,
            "recommendation_acceptance_rate": 0.0,
            "average_meal_rating": 0.0
        },
        
        "embeddings": {
            "profile_embedding": None,  # To be generated
            "preferences_embedding": None,
            "goals_embedding": None,
            "embedding_model": "text-embedding-004",
            "last_embedding_update": None
        },
        
        "privacy_settings": {
            "data_sharing_consent": True,
            "anonymized_research": False,
            "profile_visibility": "private"
        }
    }
    
    return enhanced


# ============================================================================
# DATABASE SPLIT FUNCTION
# ============================================================================

def split_and_save_data(enhanced_users: List[Dict[str, Any]]) -> None:
    """Splits enhanced user data into separate logical database components/files."""
    
    user_profiles_db = []
    user_tracking_db = []
    user_preferences_db = []
    
    for user in enhanced_users:
        user_id = user["user_id"]
        
        # 1. User Profile DB (Static/Semi-static data)
        profile_data = {
            "user_id": user_id,
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "location": user["location"],
            "health_profile": {
                "age": user["health_profile"]["age"],
                "gender": user["health_profile"]["gender"],
                "weight_kg": user["health_profile"]["weight_kg"],
                "height_cm": user["health_profile"]["height_cm"],
                "bmi": user["health_profile"]["bmi"],
                "bmi_category": user["health_profile"]["bmi_category"],
                "health_goals": user["health_profile"]["health_goals"],
                "dietary_preferences": user["health_profile"]["dietary_preferences"],
                "dietary_preference_details": user["health_profile"]["dietary_preference_details"],
                "food_allergies": user["health_profile"]["food_allergies"],
                "food_intolerances": user["health_profile"]["food_intolerances"],
                "medical_conditions": user["health_profile"]["medical_conditions"],
                "medications": user["health_profile"]["medications"],
                "activity_level": user["health_profile"]["activity_level"],
                "calculated_needs": user["health_profile"]["calculated_needs"]
            },
            "dietary_restrictions": user["dietary_restrictions"],
            "privacy_settings": user["privacy_settings"],
            "embeddings": user["embeddings"]
        }
        user_profiles_db.append(profile_data)
        
        # 2. User Tracking DB (Dynamic data, frequently updated)
        tracking_data = {
            "user_id": user_id,
            "meal_history": user["meal_history"],
            "app_preferences": user["app_preferences"],
            "tracking_data": user["tracking_data"]
        }
        user_tracking_db.append(tracking_data)

        # 3. User Preferences DB (Preference/UX data)
        preferences_data = {
            "user_id": user_id,
            "cuisine_preferences": user["cuisine_preferences"],
            "practical_constraints": user.get("practical_constraints", {})
        }
        user_preferences_db.append(preferences_data)
    
    # Save to files
    with open('db_users_profiles.json', 'w', encoding='utf-8') as f:
        json.dump(user_profiles_db, f, indent=2, ensure_ascii=False)
    print("✨ Split: User profiles saved to 'db_users_profiles.json'")

    with open('db_users_tracking.json', 'w', encoding='utf-8') as f:
        json.dump(user_tracking_db, f, indent=2, ensure_ascii=False)
    print("✨ Split: User tracking data saved to 'db_users_tracking.json'")
    
    with open('db_users_preferences.json', 'w', encoding='utf-8') as f:
        json.dump(user_preferences_db, f, indent=2, ensure_ascii=False)
    print("✨ Split: User preferences saved to 'db_users_preferences.json'")


# ============================================================================
# MAIN SCRIPT EXECUTION
# ============================================================================

def main():
    """Main function to process and split user data"""
    
    # Load original data - NOTE: A 'users.json' file must exist for this to run
    try:
        with open('users.json', 'r', encoding='utf-8') as f:
            users = json.load(f)
    except FileNotFoundError:
        print("❌ ERROR: 'users.json' not found. Please create a dummy file with user data.")
        return
    
    print(f"📊 Processing {len(users)} user profiles...")
    
    # Enhance all users
    enhanced_users = []
    for i, user in enumerate(users, 1):
        try:
            enhanced = enhance_user_profile(user)
            enhanced_users.append(enhanced)
            print(f"✅ Enhanced user {i}/{len(users)}: {user['first_name']} {user['last_name']}")
        except Exception as e:
            print(f"❌ Error enhancing user {user['user_id']}: {str(e)}")
    
    # Save enhanced users
    with open('users_enhanced.json', 'w', encoding='utf-8') as f:
        json.dump(enhanced_users, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Enhanced user data saved to 'users_enhanced.json'")
    
    # --- NEW STEP: SPLIT DATA ---
    print("\n" + "="*70)
    print("📦 SPLITTING DATA INTO DATABASE LOGICAL COMPONENTS")
    print("="*70)
    split_and_save_data(enhanced_users)
    
    # Generate summary statistics
    print("\n" + "="*70)
    print("📈 SUMMARY STATISTICS")
    print("="*70)
    
    # Gender distribution
    male_count = sum(1 for u in enhanced_users if u['health_profile']['gender'].lower() == 'male')
    female_count = sum(1 for u in enhanced_users if u['health_profile']['gender'].lower() == 'female')
    print(f"\n👥 Gender: {male_count} Male, {female_count} Female")
    
    # Age distribution
    ages = [u['health_profile']['age'] for u in enhanced_users]
    if ages:
        print(f"📅 Age: Min={min(ages)}, Max={max(ages)}, Avg={sum(ages)/len(ages):.1f}")
    
    # Most common health goals
    all_goals = []
    for u in enhanced_users:
        all_goals.extend(u['health_profile']['health_goals'])
    goal_counts = {}
    for goal in all_goals:
        goal_counts[goal] = goal_counts.get(goal, 0) + 1
    print("\n🎯 Top 5 Health Goals:")
    for goal, count in sorted(goal_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   - {goal}: {count} users")
    
    # Most common dietary preferences
    all_prefs = []
    for u in enhanced_users:
        all_prefs.extend(u['health_profile']['dietary_preferences'])
    pref_counts = {}
    for pref in all_prefs:
        pref_counts[pref] = pref_counts.get(pref, 0) + 1
    print("\n🥗 Top 5 Dietary Preferences:")
    for pref, count in sorted(pref_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   - {pref}: {count} users")
    
    # Allergen distribution
    all_allergens = []
    for u in enhanced_users:
        all_allergens.extend([a['allergen'] for a in u['health_profile']['food_allergies']])
    allergen_counts = {}
    for allergen in all_allergens:
        allergen_counts[allergen] = allergen_counts.get(allergen, 0) + 1
    print("\n⚠️  Food Allergies:")
    for allergen, count in sorted(allergen_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"   - {allergen}: {count} users")
    
    # BMI distribution
    bmi_categories = {}
    for u in enhanced_users:
        cat = u['health_profile']['bmi_category']
        bmi_categories[cat] = bmi_categories.get(cat, 0) + 1
    print("\n⚖️  BMI Distribution:")
    for cat, count in sorted(bmi_categories.items(), key=lambda x: x[1], reverse=True):
        print(f"   - {cat}: {count} users")
    
    # City distribution
    city_counts = {}
    for u in enhanced_users:
        city = u['location']['city']
        city_counts[city] = city_counts.get(city, 0) + 1
    print("\n🏙️  Location Distribution:")
    for city, count in sorted(city_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"   - {city}: {count} users")
    
    print("\n" + "="*70)
    print("✅ DATA PROCESSING COMPLETE!")
    print("="*70)
    
    # Print example enhanced user
    if enhanced_users:
        print("\n📋 EXAMPLE ENHANCED USER (ND-001):")
        print("="*70)
        example = enhanced_users[0]
        print(f"Name: {example['first_name']} {example['last_name']}")
        print(f"Location: {example['location']['city']}, {example['location']['state']}")
        print(f"Age: {example['health_profile']['age']}, Gender: {example['health_profile']['gender']}")
        print(f"BMI: {example['health_profile']['bmi']} ({example['health_profile']['bmi_category']})")
        print(f"\nHealth Goals: {', '.join(example['health_profile']['health_goals'])}")
        print(f"Dietary Preferences: {', '.join(example['health_profile']['dietary_preferences'])}")
        print(f"\nAllergies:")
        for allergy in example['health_profile']['food_allergies']:
            print(f"  - {allergy['allergen']} (Severity: {allergy['severity']})")
            print(f"    Hidden sources: {', '.join(allergy['hidden_sources'][:3])}...")
        print(f"\nCaloric Needs:")
        calc = example['health_profile']['calculated_needs']
        print(f"  - Target: {calc['target_calories']} cal/day")
        print(f"  - Protein: {calc['target_macros']['protein_g']}g ({calc['target_macros']['protein_percentage']}%)")
        print(f"  - Carbs: {calc['target_macros']['carbs_g']}g ({calc['target_macros']['carbs_percentage']}%)")
        print(f"  - Fat: {calc['target_macros']['fat_g']}g ({calc['target_macros']['fat_percentage']}%)")
        print(f"\nMicronutrient Focus:")
        for nutrient in calc['micronutrient_focus']:
            print(f"  - {nutrient}")


if __name__ == "__main__":
    main()