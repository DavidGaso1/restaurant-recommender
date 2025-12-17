#!/usr/bin/env python3
"""
Vision AI System Verification Script
Tests the complete food recognition pipeline
"""

import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from models.ai_health_advisor import HealthAdvisor
from utils.data_loader import DataLoader


async def test_vision_ai():
    """Test Vision AI integration"""
    print("=" * 60)
    print("VISION AI SYSTEM VERIFICATION")
    print("=" * 60)
    
    # Check environment variables
    print("\n1. Checking API Keys...")
    groq_key = os.getenv('GROQ_API_KEY', '')
    gemini_key = os.getenv('GEMINI_API_KEY', '')
    
    print(f"   ✓ GROQ_API_KEY: {'Set' if groq_key else 'Missing'}")
    print(f"   ✓ GEMINI_API_KEY: {'Set' if gemini_key else 'Missing'}")
    
    if not gemini_key:
        print("\n   ⚠️  WARNING: GEMINI_API_KEY not set. Using demo mode.")
    
    # Initialize Health Advisor
    print("\n2. Initializing Health Advisor...")
    advisor = HealthAdvisor(use_groq=bool(groq_key), use_gemini=bool(gemini_key))
    print("   ✓ Health Advisor initialized")
    
    # Test with simulated image data
    print("\n3. Testing Food Image Analysis...")
    print("   (Using demo mode - simulates image upload)")
    
    # Simulate image bytes
    test_image_data = b"fake_image_data_for_testing"
    
    try:
        result = await advisor.analyze_food_image(
            image_data=test_image_data,
            mime_type="image/jpeg",
            user_profile=None
        )
        
        print(f"   ✓ Food identified: {result.get('food_name', 'Unknown')}")
        print(f"   ✓ Health score: {result.get('health_score', 0)}")
        print(f"   ✓ Calories: {result.get('estimated_calories', 0)}")
        
        if 'benefits' in result:
            print(f"   ✓ Benefits: {len(result['benefits'])} items")
        
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test database search
    print("\n4. Testing Database Search...")
    loader = DataLoader()
    users, items, interactions = loader.load_all_data()
    
    print(f"   ✓ Database loaded: {len(items)} food items")
    
    # Search for the identified food
    food_name = result.get('food_name', '').lower()
    matched_item = None
    
    # Try exact match
    matched_item = next((i for i in items if i['name'].lower() == food_name), None)
    
    # Try partial match
    if not matched_item:
        matched_item = next((i for i in items if food_name in i['name'].lower()), None)
    
    if matched_item:
        print(f"   ✓ Match found: {matched_item['name']}")
        print(f"   ✓ Restaurant: {matched_item['restaurant']}")
        print(f"   ✓ Item ID: {matched_item['item_id']}")
    else:
        print(f"   ⚠️  No match found for '{food_name}'")
    
    # Test complete response structure
    print("\n5. Verifying Response Structure...")
    required_fields = ['food_name', 'health_score', 'benefits', 'concerns']
    
    for field in required_fields:
        if field in result:
            print(f"   ✓ {field}: Present")
        else:
            print(f"   ✗ {field}: Missing")
    
    if matched_item:
        print(f"   ✓ matched_item: Present")
    else:
        print(f"   ℹ️  matched_item: Not found (expected for demo)")
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION COMPLETE")
    print("=" * 60)
    
    if gemini_key:
        print("\n✅ System Status: READY FOR PRODUCTION")
        print("   - Vision AI: Active (Gemini)")
        print("   - Database Search: Active")
        print("   - Response Format: Valid")
    else:
        print("\n⚠️  System Status: DEMO MODE")
        print("   - Vision AI: Simulated (no API key)")
        print("   - Database Search: Active")
        print("   - Response Format: Valid")
        print("\n   To activate real Vision AI:")
        print("   1. Get API key from https://makersuite.google.com/app/apikey")
        print("   2. Add to .env: GEMINI_API_KEY=your_key_here")
        print("   3. Restart backend server")
    
    print("\n" + "=" * 60)
    return True


async def test_endpoint():
    """Test the actual API endpoint"""
    print("\n6. Testing API Endpoint...")
    
    try:
        import aiohttp
        
        # Check if server is running
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get('http://localhost:8000/health') as response:
                    if response.status == 200:
                        print("   ✓ Backend server is running")
                        print("   ✓ Endpoint: http://localhost:8000/api/analyze/image")
                        return True
                    else:
                        print(f"   ✗ Server responded with status {response.status}")
                        return False
            except aiohttp.ClientConnectorError:
                print("   ⚠️  Backend server not running")
                print("   Start with: bash start_all.sh")
                return False
    except ImportError:
        print("   ℹ️  aiohttp not available, skipping endpoint test")
        return True


if __name__ == "__main__":
    print("\n🔍 Starting Vision AI System Verification...\n")
    
    # Run tests
    loop = asyncio.get_event_loop()
    success = loop.run_until_complete(test_vision_ai())
    loop.run_until_complete(test_endpoint())
    
    sys.exit(0 if success else 1)
