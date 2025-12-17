#!/usr/bin/env python3
"""
Data Consolidation Script
Merges user data from AI-Health-Advisor into the main restaurant-recommendation-system
Adds mock location data for Abuja, Nigeria
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any
import random

# Paths
BASE_DIR = Path("/Users/Shield/Downloads/restaurant-recommendation-system")
AI_ADVISOR_DATA = BASE_DIR / "AI-Health-Advisor" / "Code" / "data"
MAIN_DATA = BASE_DIR / "data"

# Abuja neighborhoods for mock location data
ABUJA_NEIGHBORHOODS = [
    {"neighborhood": "Wuse", "area": "Wuse Zone 1-7"},
    {"neighborhood": "Maitama", "area": "Maitama District"},
    {"neighborhood": "Asokoro", "area": "Asokoro Extension"},
    {"neighborhood": "Garki", "area": "Garki Area 1-11"},
    {"neighborhood": "Gwarinpa", "area": "Gwarinpa Estate"},
    {"neighborhood": "Jabi", "area": "Jabi Lake Mall Area"},
    {"neighborhood": "Utako", "area": "Utako District"},
    {"neighborhood": "Lokogoma", "area": "Lokogoma District"},
    {"neighborhood": "Life Camp", "area": "Life Camp"},
    {"neighborhood": "Kubwa", "area": "Kubwa"},
]


def load_json(filepath: Path) -> List[Dict]:
    """Load JSON file"""
    if not filepath.exists():
        print(f"Warning: {filepath} not found")
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(data: List[Dict], filepath: Path):
    """Save JSON file with pretty formatting"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(data)} records to {filepath}")


def migrate_old_users_to_nd_format(old_users: List[Dict]) -> List[Dict]:
    """
    Migrate old simple users (user_001, etc.) to the enhanced ND format.
    All migrated users will be based in Abuja, Nigeria.
    """
    migrated = []
    
    for i, user in enumerate(old_users):
        old_id = user.get("user_id", f"user_{i+1:03d}")
        new_id = f"ND-M{i+1:03d}"  # M for Migrated
        
        name_parts = user.get("name", "Unknown User").split(" ", 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        
        # Pick random Abuja neighborhood
        location_data = random.choice(ABUJA_NEIGHBORHOODS)
        
        # Convert simple allergies to enhanced format
        allergies = []
        for allergy in user.get("allergies", []):
            allergies.append({
                "allergen": allergy.capitalize(),
                "severity": "moderate",
                "specific_types": [allergy.lower()],
                "hidden_sources": [],
                "safe_alternatives": [],
                "cross_contamination_risk": "moderate"
            })
        
        # Map simple dietary preferences to enhanced format
        dietary_prefs = user.get("dietary_preferences", [])
        if "none" in dietary_prefs:
            dietary_prefs = []
        
        migrated_user = {
            "user_id": new_id,
            "migrated_from": old_id,  # Keep reference to old ID
            "first_name": first_name,
            "last_name": last_name,
            "location": {
                "city": "Abuja",
                "state": "FCT",
                "country": "Nigeria",
                "neighborhood": location_data["neighborhood"],
                "area": location_data["area"],
                "timezone": "Africa/Lagos",
                "regional_cuisines": user.get("favorite_cuisines", [])
            },
            "health_profile": {
                "age": random.randint(25, 55),
                "gender": random.choice(["Male", "Female"]),
                "weight_kg": round(random.uniform(55, 95), 1),
                "height_cm": random.randint(155, 190),
                "bmi": None,  # Will be calculated
                "bmi_category": None,
                "health_goals": ["General wellness"],
                "dietary_preferences": dietary_prefs,
                "food_allergies": allergies,
                "food_intolerances": [],
                "medical_conditions": [],
                "activity_level": random.choice(["light", "moderate", "active"]),
                "calculated_needs": {}
            },
            "dietary_restrictions": {
                "religious": [],
                "ethical": [],
                "lifestyle": dietary_prefs,
                "temporary": []
            },
            "favorite_cuisines": user.get("favorite_cuisines", []),
            "disliked_ingredients": user.get("disliked_ingredients", []),
            "privacy_settings": {
                "data_sharing_consent": True,
                "profile_visibility": "private"
            }
        }
        
        # Calculate BMI
        height_m = migrated_user["health_profile"]["height_cm"] / 100
        weight = migrated_user["health_profile"]["weight_kg"]
        bmi = round(weight / (height_m ** 2), 1)
        migrated_user["health_profile"]["bmi"] = bmi
        
        if bmi < 18.5:
            migrated_user["health_profile"]["bmi_category"] = "Underweight"
        elif bmi < 25:
            migrated_user["health_profile"]["bmi_category"] = "Normal weight"
        elif bmi < 30:
            migrated_user["health_profile"]["bmi_category"] = "Overweight"
        else:
            migrated_user["health_profile"]["bmi_category"] = "Obese"
        
        migrated.append(migrated_user)
    
    return migrated


def consolidate_users():
    """Main function to consolidate all user data"""
    print("=" * 60)
    print("USER DATA CONSOLIDATION")
    print("=" * 60)
    
    # 1. Load existing AI-Health-Advisor users
    ai_users = load_json(AI_ADVISOR_DATA / "db_users_profiles.json")
    print(f"Loaded {len(ai_users)} users from AI-Health-Advisor")
    
    # 2. Load old sample users
    old_users = load_json(MAIN_DATA / "sample_users.json")
    print(f"Loaded {len(old_users)} users from sample_users.json")
    
    # 3. Migrate old users to ND format
    migrated_users = migrate_old_users_to_nd_format(old_users)
    print(f"Migrated {len(migrated_users)} old users to ND format")
    
    # 4. Combine all users (AI users + migrated users)
    all_users = ai_users + migrated_users
    
    # 5. Check for duplicates by user_id
    user_ids = [u["user_id"] for u in all_users]
    duplicates = set([x for x in user_ids if user_ids.count(x) > 1])
    if duplicates:
        print(f"Warning: Found duplicate user_ids: {duplicates}")
    
    # 6. Save consolidated users
    save_json(all_users, MAIN_DATA / "users.json")
    
    # 7. Backup old file
    backup_path = MAIN_DATA / "sample_users.json.backup"
    if (MAIN_DATA / "sample_users.json").exists():
        import shutil
        shutil.copy(MAIN_DATA / "sample_users.json", backup_path)
        print(f"Backed up old sample_users.json to {backup_path}")
    
    print(f"\n✓ Total users in consolidated file: {len(all_users)}")
    return all_users


def copy_preferences_and_tracking():
    """Copy user preferences and tracking data"""
    print("\n" + "=" * 60)
    print("COPYING PREFERENCES AND TRACKING DATA")
    print("=" * 60)
    
    # Copy preferences
    prefs = load_json(AI_ADVISOR_DATA / "db_users_preferences.json")
    if prefs:
        save_json(prefs, MAIN_DATA / "user_preferences.json")
    
    # Copy tracking
    tracking = load_json(AI_ADVISOR_DATA / "db_users_tracking.json")
    if tracking:
        save_json(tracking, MAIN_DATA / "user_tracking.json")


def add_location_to_restaurants():
    """Add mock Abuja location data to restaurants"""
    print("\n" + "=" * 60)
    print("ADDING LOCATION DATA TO RESTAURANTS")
    print("=" * 60)
    
    restaurants = load_json(MAIN_DATA / "sample_restaurants.json")
    
    # Get unique restaurants
    unique_restaurants = set(item.get("restaurant", "Unknown") for item in restaurants)
    
    # Assign each restaurant a location
    restaurant_locations = {}
    neighborhoods = ABUJA_NEIGHBORHOODS.copy()
    
    for i, restaurant in enumerate(unique_restaurants):
        loc = neighborhoods[i % len(neighborhoods)]
        restaurant_locations[restaurant] = {
            "city": "Abuja",
            "state": "FCT",
            "country": "Nigeria",
            "neighborhood": loc["neighborhood"],
            "area": loc["area"],
            "coordinates": {
                "lat": round(9.0765 + random.uniform(-0.05, 0.05), 4),
                "lng": round(7.3986 + random.uniform(-0.05, 0.05), 4)
            },
            "delivery_radius_km": random.choice([3, 5, 7, 10]),
            "opening_hours": {
                "monday": "08:00-22:00",
                "tuesday": "08:00-22:00",
                "wednesday": "08:00-22:00",
                "thursday": "08:00-22:00",
                "friday": "08:00-23:00",
                "saturday": "09:00-23:00",
                "sunday": "10:00-21:00"
            }
        }
    
    # Add location to each food item
    for item in restaurants:
        restaurant_name = item.get("restaurant", "Unknown")
        item["location"] = restaurant_locations.get(restaurant_name, {})
    
    # Save updated restaurants
    save_json(restaurants, MAIN_DATA / "restaurants.json")
    
    # Backup old file
    backup_path = MAIN_DATA / "sample_restaurants.json.backup"
    import shutil
    shutil.copy(MAIN_DATA / "sample_restaurants.json", backup_path)
    print(f"Backed up old sample_restaurants.json to {backup_path}")
    
    print(f"✓ Added location data to {len(restaurants)} food items from {len(unique_restaurants)} restaurants")


def main():
    """Run all consolidation steps"""
    print("\n" + "=" * 60)
    print("DATA CONSOLIDATION SCRIPT")
    print("=" * 60 + "\n")
    
    # Step 1: Consolidate users
    consolidate_users()
    
    # Step 2: Copy preferences and tracking
    copy_preferences_and_tracking()
    
    # Step 3: Add location to restaurants
    add_location_to_restaurants()
    
    print("\n" + "=" * 60)
    print("✓ DATA CONSOLIDATION COMPLETE")
    print("=" * 60)
    print("\nNew files created:")
    print(f"  - {MAIN_DATA / 'users.json'}")
    print(f"  - {MAIN_DATA / 'user_preferences.json'}")
    print(f"  - {MAIN_DATA / 'user_tracking.json'}")
    print(f"  - {MAIN_DATA / 'restaurants.json'}")


if __name__ == "__main__":
    main()
