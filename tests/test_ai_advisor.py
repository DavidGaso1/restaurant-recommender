"""
Test script for AI Health Advisor
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

sys.path.insert(0, os.path.dirname(__file__))

from models.ai_health_advisor import HealthAdvisor


async def _run_health_advisor_test():
    """Test the health advisor with sample data (Async implementation)"""
    print("="*80)
    print("AI HEALTH ADVISOR TEST")
    print("="*80)
    
    # Check API keys
    groq_key = os.getenv('GROQ_API_KEY', '')
    gemini_key = os.getenv('GEMINI_API_KEY', '')
    
    print("\n1. Checking API Configuration...")
    if groq_key:
        print("   ✓ Groq API key found")
    else:
        print("   ✗ Groq API key not found")
    
    if gemini_key:
        print("   ✓ Gemini API key found")
    else:
        print("   ✗ Gemini API key not found")
    
    if not groq_key and not gemini_key:
        print("\n   No API keys configured. Using rule-based analysis.")
        print("    To test AI features, add API keys to .env file")
    
    # Initialize health advisor
    print("\n2. Initializing Health Advisor...")
    advisor = HealthAdvisor(use_groq=True, use_gemini=True)
    print("   ✓ Health Advisor initialized")
    
    # Test data
    test_food = {
        'item_id': 'test_001',
        'name': 'Grilled Salmon with Vegetables',
        'restaurant': 'Health Kitchen',
        'cuisine': 'Mediterranean',
        'dietary_tags': ['pescatarian', 'gluten-free', 'low-carb'],
        'ingredients': ['salmon', 'broccoli', 'olive-oil', 'lemon', 'garlic'],
        'nutrition': {
            'calories': 420,
            'protein': 45,
            'carbs': 12,
            'fat': 22
        }
    }
    
    test_user = {
        'user_id': 'test_user',
        'name': 'Test User',
        'dietary_preferences': ['pescatarian', 'low-carb'],
        'allergies': [],
        'favorite_cuisines': ['Mediterranean', 'Asian']
    }
    
    # Run analysis
    print("\n3. Analyzing Food Item...")
    print(f"   Food: {test_food['name']}")
    print(f"   Calories: {test_food['nutrition']['calories']} kcal")
    print(f"   Protein: {test_food['nutrition']['protein']}g")
    print(f"   Dietary Tags: {', '.join(test_food['dietary_tags'])}")
    
    print("\n4. Running Health Analysis...")
    analysis = await advisor.analyze_food_item(test_food, test_user)
    
    print("\n" + "="*80)
    print("ANALYSIS RESULTS")
    print("="*80)
    
    # Display results
    print(f"\n Food: {analysis['food_name']}")
    print(f" Health Score: {analysis.get('health_score', 'N/A')}/100")
    
    if 'nutritional_highlights' in analysis and analysis['nutritional_highlights']:
        print("\n✨ Nutritional Highlights:")
        for highlight in analysis['nutritional_highlights']:
            print(f"   • {highlight}")
    
    if 'ai_insights' in analysis and analysis['ai_insights']:
        print("\n AI Insights:")
        if 'groq' in analysis['ai_insights']:
            print("\n    Groq Analysis:")
            print("   " + "-"*76)
            for line in analysis['ai_insights']['groq'].split('\n'):
                print(f"   {line}")
        
        if 'gemini' in analysis['ai_insights']:
            print("\n   ✨ Gemini Flash 2.5 Analysis:")
            print("   " + "-"*76)
            for line in analysis['ai_insights']['gemini'].split('\n'):
                print(f"   {line}")
    else:
        print("\n Rule-Based Analysis:")
        if 'health_benefits' in analysis:
            for benefit in analysis.get('health_benefits', []):
                print(f"   • {benefit}")
    
    print("\n" + "="*80)
    print("TEST COMPLETED SUCCESSFULLY!")
    print("="*80)
    
    # Meal plan test
    print("\n\n5. Testing Meal Plan Analysis...")
    test_meals = [test_food] * 3  # Simulate 3 meals
    
    print("   Analyzing meal plan...")
    meal_advice = await advisor.generate_meal_plan_advice(test_meals, test_user)
    
    print("\n" + "="*80)
    print("MEAL PLAN ANALYSIS")
    print("="*80)
    
    if 'overall_balance' in meal_advice:
        balance = meal_advice['overall_balance']
        print(f"\n  Nutritional Balance: {balance['message']}")
        if 'protein_pct' in balance:
            print(f"   Protein: {balance['protein_pct']}%")
            print(f"   Carbs: {balance['carbs_pct']}%")
            print(f"   Fat: {balance['fat_pct']}%")
    
    if 'ai_recommendations' in meal_advice and meal_advice['ai_recommendations']:
        print("\n AI Meal Plan Recommendations:")
        
        if 'groq' in meal_advice['ai_recommendations']:
            print("\n    From Groq:")
            print("   " + "-"*76)
            for line in meal_advice['ai_recommendations']['groq'].split('\n'):
                print(f"   {line}")
        
        if 'gemini' in meal_advice['ai_recommendations']:
            print("\n   ✨ From Gemini Flash 2.5:")
            print("   " + "-"*76)
            for line in meal_advice['ai_recommendations']['gemini'].split('\n'):
                print(f"   {line}")
    
    if meal_advice.get('health_tips'):
        print("\n Health Tips:")
        for tip in meal_advice['health_tips']:
            print(f"   • {tip}")
    
    print("\n" + "="*80)
    print("ALL TESTS COMPLETED!")
    print("="*80)


def test_health_advisor():
    """Sync wrapper for async test"""
    asyncio.run(_run_health_advisor_test())


if __name__ == "__main__":
    try:
        asyncio.run(test_health_advisor())
    except Exception as e:
        print(f"\n Error during testing: {e}")
        import traceback
        traceback.print_exc()