import sys
import os
import traceback
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Robust path setup: Ensure the script finds local modules
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from models.hybrid_recommender import HybridRecommender
    from models.ai_health_advisor import HealthAdvisorV2
    from utils.data_loader import DataLoader
    from utils.preprocessing import DataPreprocessor
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure you are running this script from the project root directory.")
    sys.exit(1)


def print_separator():
    """Print a separator line"""
    print("\n" + "="*80 + "\n")


def display_recommendations(recommendations, title="Recommendations", show_health=False, health_insights=None):
    """Display recommendations in a formatted way"""
    print(f"\n{title}:")
    print("-" * 80)
    
    if not recommendations:
        print("No recommendations found.")
        return
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['name']}")
        print(f"   Restaurant: {rec['restaurant']}")
        print(f"   Cuisine: {rec['cuisine']}")
        print(f"   Score: {rec['score']:.2f}")
        if 'dietary_tags' in rec and rec['dietary_tags']:
            print(f"   Dietary: {', '.join(rec['dietary_tags'])}")
        if 'calories' in rec:
            print(f"   Calories: {rec['calories']}")
        
        # Show health insights if available
        if show_health and health_insights and (i-1) < len(health_insights):
            insight = health_insights[i-1]
            if insight and 'health_score' in insight:
                print(f"   Health Score: {insight['health_score']}/100")
            if insight and insight.get('nutritional_highlights'):
                highlights = insight['nutritional_highlights'][:2]
                for h in highlights:
                    print(f"   ✓ {h}")


def display_user_profile(user, loader, items, interactions):
    """Display user profile information"""
    print(f"\nUser Profile: {user['name']} ({user['user_id']})")
    print("-" * 80)
    
    if user.get('dietary_preferences'):
        print(f"Dietary Preferences: {', '.join(user['dietary_preferences'])}")
    
    if user.get('allergies'):
        print(f"Allergies: {', '.join(user['allergies'])}")
    
    if user.get('favorite_cuisines'):
        print(f"Favorite Cuisines: {', '.join(user['favorite_cuisines'])}")
    
    # Show past orders
    user_orders = loader.get_user_interactions(interactions, user['user_id'])
    if user_orders:
        print(f"\nPast Orders ({len(user_orders)} total):")
        for interaction in user_orders[-5:]:  # Show last 5
            item = loader.get_item_by_id(items, interaction['item_id'])
            if item:
                print(f"  - {item['name']} (Rating: {interaction['rating']}/5)")


def display_ai_insights(ai_insights, food_name):
    """Display CHI insights from Groq and Gemini"""
    print(f"\n{'='*80}")
    print(f" CHI HEALTH ANALYSIS: {food_name}")
    print('='*80)
    
    if 'groq' in ai_insights:
        print("\n🚀 GROQ AI Analysis:")
        print('-'*80)
        print(ai_insights['groq'])
    
    if 'gemini' in ai_insights:
        print("\n✨ GEMINI Flash 2.5 Analysis:")
        print('-'*80)
        print(ai_insights['gemini'])
    
    if not ai_insights:
        print("\nℹ No CHI insights available (API keys not configured)")
    
    print(f"\n{'='*80}")


def main():
    """Main application function"""
    print("="*80)
    print("RESTAURANT RECOMMENDATION SYSTEM WITH AI HEALTH INSIGHTS".center(80))
    print("Powered by Groq & Gemini Flash 2.5".center(80))
    print("="*80)
    
    # Load data
    print("\n1. Loading data...")
    try:
        loader = DataLoader()
        users, items, interactions = loader.load_all_data()
        print(f"   ✓ Loaded {len(users)} users")
        print(f"   ✓ Loaded {len(items)} food items")
        print(f"   ✓ Loaded {len(interactions)} interactions")
    except Exception as e:
        print(f"   ❌ Failed to load data: {e}")
        return

    # Preprocess data
    print("\n2. Preprocessing data...")
    try:
        preprocessor = DataPreprocessor()
        items = preprocessor.handle_missing_data(items)
        print("   ✓ Data preprocessing complete")
    except Exception as e:
        print(f"   ❌ Preprocessing failed: {e}")
        return
    
    # Initialize and train recommender
    print("\n3. Training recommendation models...")
    recommender = HybridRecommender(
        collab_weight=0.5,
        content_weight=0.5,
        method='user-based'
    )
    recommender.fit(users, items, interactions)
    print("   ✓ Models trained successfully")
    
    # Initialize AI health advisor
    print("\n4. Initializing AI Health Advisor...")
    health_advisor = HealthAdvisorV2(use_groq=True, use_gemini=True)
    
    # Check for API keys
    groq_key = os.getenv('GROQ_API_KEY', '')
    gemini_key = os.getenv('GEMINI_API_KEY', '')
    
    if groq_key:
        print("   ✓ Groq AI enabled")
    if gemini_key:
        print("   ✓ Gemini Flash 2.5 enabled")
    
    if not groq_key and not gemini_key:
        print("    CHI Health Advisor using rule-based analysis")
        print("    Tip: Set GROQ_API_KEY and/or GEMINI_API_KEY for CHI insights")
    
    print_separator()
    
    # Demo: Get recommendations for different users
    demo_users = ["user_001", "user_003", "user_005"]
    
    for user_id in demo_users:
        user = loader.get_user_by_id(users, user_id)
        if not user:
            continue
        
        # Display user profile
        display_user_profile(user, loader, items, interactions)
        
        print_separator()
        
        # Get personalized recommendations
        print(f"\nGetting personalized recommendations for {user['name']}...")
        
        # FIX: Reduced top_n to 5 for demo to prevent API rate limits
        recommendations = recommender.recommend(
            user_id,
            top_n=5, 
            filter_dietary=True,
            exclude_rated=True
        )
        
        # Get health insights
        print("\n🧬 Analyzing health benefits (Top 5)...")
        health_insights = []
        for rec in recommendations:
            # Using sync version
            try:
                insight = health_advisor.analyze_food_item_sync(rec, user)
                health_insights.append(insight)
            except Exception as e:
                print(f"   Warning: Could not analyze {rec['name']}: {e}")
                health_insights.append({})

        display_recommendations(recommendations, "Top 5 Personalized Recommendations", 
                              show_health=True, health_insights=health_insights)
        
        print_separator()
    
    # Demo: Get trending items
    print("\nTRENDING FOODS")
    trending = recommender.get_trending_items(time_window_days=30, top_n=5)
    
    if trending:
        print("-" * 80)
        for i, item in enumerate(trending, 1):
            print(f"\n{i}. {item['name']}")
            print(f"   Restaurant: {item['restaurant']}")
            print(f"   Cuisine: {item['cuisine']}")
            # Handle cases where recent_orders might be missing
            print(f"   Recent Orders: {item.get('recent_orders', 'N/A')}")
    
    print_separator()
    
    # Demo: Get similar items
    print("\nFINDING SIMILAR ITEMS")
    sample_item_id = "food_001" 
    sample_item = loader.get_item_by_id(items, sample_item_id)
    
    if sample_item:
        print(f"\nItems similar to: {sample_item['name']}")
        similar_items = recommender.recommend_similar_to_item(
            sample_item_id,
            top_n=5
        )
        
        if similar_items:
            print("-" * 80)
            for i, item in enumerate(similar_items, 1):
                print(f"\n{i}. {item['name']}")
                print(f"   Restaurant: {item['restaurant']}")
                print(f"   Cuisine: {item['cuisine']}")
                print(f"   Similarity: {item['similarity']:.2f}")
    
    print_separator()
    
    # Interactive mode
    print("\nINTERACTIVE MODE")
    print("Enter a user ID to get recommendations, or 'quit' to exit.")
    # Safely get available IDs
    available_ids = [u['user_id'] for u in users] if users else []
    print(f"Available users: {', '.join(available_ids[:10])}...")
    
    while True:
        user_input = input("\nEnter user ID: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using the Restaurant Recommendation System!")
            break
        
        user = loader.get_user_by_id(users, user_input)
        if not user:
            print(f"User '{user_input}' not found. Please try again.")
            continue
        
        # Display user profile
        display_user_profile(user, loader, items, interactions)
        
        # Get recommendations
        print(f"\nGenerating recommendations...")
        recommendations = recommender.recommend(
            user_input,
            top_n=10,
            filter_dietary=True,
            exclude_rated=True
        )
        
        if not recommendations:
            print("No suitable recommendations found based on criteria.")
            continue

        # Optimization: Only analyze top 5 for initial display to save API calls/time
        display_recs = recommendations[:5]
        
        print("   Generating quick health insights...")
        health_insights = []
        for rec in display_recs:
            # Assuming analyze_food_item_sync can run a "lite" version or just accept that it runs fully
            insight = health_advisor.analyze_food_item_sync(rec, user)
            health_insights.append(insight)
        
        display_recommendations(display_recs, "Your Personalized Recommendations",
                              show_health=True, health_insights=health_insights)
        
        # Ask if user wants detailed CHI analysis
        if groq_key or gemini_key:
            chi_analysis = input("\nWould you like detailed CHI health analysis from Groq/Gemini for the top 3 items? (y/n): ").strip().lower()
            if chi_analysis == 'y' and display_recs:
                print("\n Generating CHI Health Analysis...")
                
                try:
                    # Reuse the existing insights if they contain CHI data, otherwise logic handles it
                    count = 0
                    for i, rec in enumerate(display_recs[:3]):
                        # Check if we already have the detailed insight from the previous loop
                        # If your analyze_food_item_sync gets everything in one go, we can reuse 'health_insights'
                        current_insight = health_insights[i] if i < len(health_insights) else None
                        
                        if current_insight and 'chi_insights' in current_insight and current_insight['chi_insights']:
                             display_ai_insights(current_insight['chi_insights'], rec['name'])
                             count += 1
                        else:
                             # If for some reason the previous call was "lite", run full analysis here
                             print(f"   Analyzing {rec['name']}...")
                             full_insight = health_advisor.analyze_food_item_sync(rec, user) 
                             if 'chi_insights' in full_insight:
                                 display_ai_insights(full_insight['chi_insights'], rec['name'])
                             else:
                                 print(f"\n  CHI insights not available for {rec['name']}")
                    
                except Exception as e:
                    print(f"\n  Could not generate CHI analysis: {e}")
        
        # Show meal plan advice
        meal_plan = input("\nWould you like overall meal plan health advice based on these options? (y/n): ").strip().lower()
        if meal_plan == 'y' and recommendations:
            # Use top 5 for meal plan context
            advice = health_advisor.generate_meal_plan_advice_sync(recommendations[:5], user)
            
            print("\n" + "="*80)
            print("MEAL PLAN HEALTH ANALYSIS")
            print("="*80)
            
            if 'overall_balance' in advice:
                balance = advice['overall_balance']
                print(f"\n Nutritional Balance: {balance.get('message', 'Balanced')}")
                if 'protein_pct' in balance:
                    print(f"   Protein: {balance['protein_pct']}%")
                    print(f"   Carbs: {balance['carbs_pct']}%")
                    print(f"   Fat: {balance['fat_pct']}%")
            
            # Show CHI recommendations if available
            if 'chi_recommendations' in advice and advice['chi_recommendations']:
                if 'groq' in advice['chi_recommendations']:
                    print("\n🚀 GROQ CHI Meal Plan Analysis:")
                    print('-'*80)
                    print(advice['chi_recommendations']['groq'])
                
                if 'gemini' in advice['chi_recommendations']:
                    print("\n✨ GEMINI Flash 2.5 Meal Plan Analysis:")
                    print('-'*80)
                    print(advice['chi_recommendations']['gemini'])
            
            if advice.get('health_tips'):
                print("\n HEALTH TIPS:")
                for tip in advice['health_tips']:
                    print(f"  • {tip}")
            
            print("\n" + "="*80)
        
        # Ask if user wants to see recommendation explanation
        explain = input("\nWould you like to see how recommendations were calculated? (y/n): ").strip().lower()
        if explain == 'y' and recommendations:
            item_id = recommendations[0]['item_id']
            explanation = recommender.get_explanation(user_input, item_id)
            
            print("\nRecommendation Algorithm Explanation:")
            print("-" * 80)
            print(f"Collaborative Filtering Score: {explanation['collaborative_score']:.2f}")
            print(f"Content-Based Score: {explanation['content_score']:.2f}")
            print(f"Hybrid Score: {explanation['hybrid_score']:.2f}")
            
            if explanation['similar_users']:
                print(f"\nSimilar users who influenced this recommendation:")
                for similar_user_id, similarity in explanation['similar_users']:
                    similar_user = loader.get_user_by_id(users, similar_user_id)
                    if similar_user:
                        print(f"  - {similar_user['name']} (Similarity: {similarity:.2f})")


        @app.post("/api/db/users", tags=["Database - Users"], summary="Create new user (DB)")
async def create_user_db(
    name: str = Body(...),
    email: Optional[str] = Body(None),
    db: Session = Depends(get_db)
):
    \"\"\"Create a new user in the database\"\"\"
    return await db_create_user(name, email, db)


@app.get("/api/db/users/{user_id}", tags=["Database - Users"], summary="Get user profile (DB)")
async def get_user_db(user_id: str, db: Session = Depends(get_db)):
    \"\"\"Get user profile from database\"\"\"
    return await db_get_user_profile(user_id, db)


@app.get("/api/db/users/{user_id}/ratings", tags=["Database - Users"], 
         summary="Get user ratings (DB)")
async def get_user_ratings_db(user_id: str, db: Session = Depends(get_db)):
    \"\"\"Get all ratings from a user\"\"\"
    return await db_get_user_ratings(user_id, db)


@app.post("/api/db/items", tags=["Database - Items"], summary="Create food item (DB)")
async def create_food_item_db(
    name: str = Body(...),
    restaurant: str = Body(...),
    cuisine: str = Body(...),
    category: str = Body(...),
    db: Session = Depends(get_db)
):
    \"\"\"Create a new food item in the database\"\"\"
    return await db_create_food_item(name, restaurant, cuisine, category, db)


@app.get("/api/db/items/{item_id}", tags=["Database - Items"],
         summary="Get food item (DB)")
async def get_food_item_db(item_id: str, db: Session = Depends(get_db)):
    \"\"\"Get detailed food item info from database\"\"\"
    return await db_get_food_item_details(item_id, db)


@app.get("/api/db/items/search", tags=["Database - Items"],
         summary="Search food items (DB)")
async def search_food_items_db(
    cuisine: Optional[str] = Query(None),
    restaurant: Optional[str] = Query(None),
    dietary_tag: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    \"\"\"Search food items in database\"\"\"
    return await db_search_food_items(db, cuisine, restaurant, dietary_tag)


@app.post("/api/db/ratings", tags=["Database - Ratings"],
         summary="Rate food item (DB)")
async def rate_item_db(
    user_id: str = Body(...),
    item_id: str = Body(...),
    rating: int = Body(..., ge=1, le=5),
    review: Optional[str] = Body(None),
    db: Session = Depends(get_db)
):
    \"\"\"Rate a food item in the database\"\"\"
    return await db_rate_food_item(user_id, item_id, rating, review, db)


@app.get("/api/db/items/{item_id}/ratings", tags=["Database - Ratings"],
         summary="Get item ratings (DB)")
async def get_item_ratings_db(item_id: str, db: Session = Depends(get_db)):
    \"\"\"Get all ratings for a food item\"\"\"
    return await db_get_food_item_ratings(item_id, db)


@app.post("/api/db/cache/analysis", tags=["Database - Cache"],
         summary="Cache analysis (DB)")
async def cache_analysis_db(
    food_name: str = Body(...),
    analysis_data: dict = Body(...),
    expires_hours: int = Body(default=24),
    db: Session = Depends(get_db)
):
    \"\"\"Cache AI analysis result\"\"\"
    return await db_cache_analysis(food_name, analysis_data, expires_hours, db)


@app.get("/api/db/cache/analysis/{food_name}", tags=["Database - Cache"],
         summary="Get cached analysis (DB)")
async def get_cached_analysis_db(food_name: str, db: Session = Depends(get_db)):


    \"\"\"Get cached analysis result\"\"\"   
    
    return await db_get_cached_analysis(food_name, db) 

     if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        traceback.print_exc()