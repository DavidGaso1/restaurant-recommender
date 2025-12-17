import sys
import os

# Add parent directory to path to import models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.rag_engine import RAGEngine

def seed_knowledge_base():
    print("Initializing RAG Engine...")
    rag = RAGEngine()
    
    knowledge_base = [
        {
            "id": "macro_protein_001",
            "text": "Protein is essential for building and repairing tissues. It is made up of amino acids, some of which are essential and must be obtained from food. Good sources include lean meats, poultry, fish, eggs, dairy, legumes, and nuts. The recommended dietary allowance (RDA) is 0.8 grams per kilogram of body weight.",
            "metadata": {"topic": "macronutrients", "subtopic": "protein", "source": "general_nutrition"}
        },
        {
            "id": "macro_carbs_001",
            "text": "Carbohydrates are the body's primary energy source. They are broken down into glucose, which fuels the brain and muscles. Complex carbohydrates (whole grains, vegetables) provide sustained energy and fiber, while simple carbohydrates (sugar, refined grains) cause rapid blood sugar spikes.",
            "metadata": {"topic": "macronutrients", "subtopic": "carbohydrates", "source": "general_nutrition"}
        },
        {
            "id": "macro_fats_001",
            "text": "Dietary fats are crucial for hormone production, nutrient absorption (vitamins A, D, E, K), and cell health. Unsaturated fats (olive oil, avocado, nuts) are heart-healthy, while saturated fats should be limited. Trans fats should be avoided entirely.",
            "metadata": {"topic": "macronutrients", "subtopic": "fats", "source": "general_nutrition"}
        },
        {
            "id": "diet_keto_001",
            "text": "The ketogenic diet is a high-fat, adequate-protein, low-carbohydrate diet that forces the body to burn fats rather than carbohydrates. It typically involves reducing carbohydrate intake to less than 50 grams per day to enter a metabolic state called ketosis.",
            "metadata": {"topic": "diets", "subtopic": "keto", "source": "diet_science"}
        },
        {
            "id": "diet_mediterranean_001",
            "text": "The Mediterranean diet emphasizes plant-based foods, healthy fats (olive oil), and moderate consumption of fish and poultry. It is associated with reduced risk of heart disease and improved longevity due to its high content of antioxidants and anti-inflammatory compounds.",
            "metadata": {"topic": "diets", "subtopic": "mediterranean", "source": "diet_science"}
        },
        {
            "id": "health_fiber_001",
            "text": "Dietary fiber is the indigestible part of plant foods. It promotes digestive health, helps control blood sugar levels, and lowers cholesterol. Soluble fiber (oats, apples) dissolves in water, while insoluble fiber (whole wheat, nuts) adds bulk to stool.",
            "metadata": {"topic": "health", "subtopic": "fiber", "source": "general_nutrition"}
        },
        {
            "id": "health_hydration_001",
            "text": "Hydration is vital for every system in the body. Water regulates body temperature, lubricates joints, and transports nutrients. Dehydration can lead to fatigue, headaches, and impaired cognitive function. General recommendation is about 2-3 liters per day.",
            "metadata": {"topic": "health", "subtopic": "hydration", "source": "general_nutrition"}
        }
    ]
    
    print(f"Seeding {len(knowledge_base)} documents...")
    for item in knowledge_base:
        success = rag.ingest_text(
            text=item["text"],
            metadata=item["metadata"],
            source_id=item["id"]
        )
        if success:
            print(f"✓ Ingested: {item['id']}")
        else:
            print(f"✗ Failed: {item['id']}")
            
    print("\nKnowledge base seeding complete!")
    print(f"Total documents: {rag.get_stats()['count']}")

if __name__ == "__main__":
    seed_knowledge_base()
