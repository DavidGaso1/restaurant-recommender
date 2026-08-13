#!/usr/bin/env python3
"""
Nutridine Smart AI Health Advisor - Unified Interface
Refactored to use the robust NutritionRAGEngine and Personalization features
"""

import os
import sys
import json
import logging
from pathlib import Path
from dotenv import load_dotenv

# Add Code directory to path ensures imports work from project root or Code/ subdir
sys.path.insert(0, str(Path(__file__).parent))

# Import the robust engine and loader
import asyncio
from vector_db_rag import NutritionRAGEngine, UserProfileLoader, RetrievalConfig
from vector_db_ingest import NutritionVectorDB, NigerianFoodIngester
from advisor_utils import load_yaml_config, INGESTION_CONFIG_PATH

# Setup logging
logging.basicConfig(level=logging.ERROR)  # Reduce noise for the user
logger = logging.getLogger(__name__)

load_dotenv()
os.environ["TOKENIZERS_PARALLELISM"] = "false"

class SmartNutritionAdvisor:
    """
    Unified Nutrition Advisor Interface.
    Wraps the robust RAG engine and adds user session management.
    """
    
    def __init__(self):
        print("\n⏳ Initializing core systems...")
        
        # Initialize User Loader
        # Initialize User Loader
        self.user_loader = UserProfileLoader()
        self.current_user = None
        self.cuisine_preference = "both"
        
        # Check for updates (New Features/Data)
        self._check_for_updates()
        
        # Initialize Vector DB
        print("   • Loading knowledge base...")
        self.vector_db = NutritionVectorDB()
        self.vector_db.initialize_db(delete_existing=False)
        
        # Determine LLM Provider
        llm_provider = "gemini" if os.getenv("GEMINI_API_KEY") else "groq"
        print(f"   • Connecting to AI Brain ({llm_provider})...")
        
        # Initialize RAG Engine
        self.rag_engine = NutritionRAGEngine(
            vector_db=self.vector_db,
            llm_provider=llm_provider,
            retrieval_config=RetrievalConfig(
                n_results=5,
                use_query_expansion=True
            ),
            enable_memory=True,
            enable_caching=True
        )
        print("✓ Systems Ready!")

    def _check_for_updates(self):
        """Check for and ingest Nigerian food data if needed"""
        print("   • Checking knowledge base status...")
        try:
            ingester = NigerianFoodIngester()
            count = ingester.vector_db.initialize_db().count()
            
            if count < 10:  # Database is empty/small, ingest Nigerian foods
                print("     -> Initializing Nigerian food database...")
                ingester.ingest_nigerian_food_database()
                print("     -> Nigerian food database loaded.")
            else:
                print(f"     -> Knowledge base ready ({count} documents).")
                
        except Exception as e:
            print(f"     -> Update check skipped: {e}")

    def login(self, user_id: str) -> bool:
        """Log in a user by ID"""
        profile = self.user_loader.get_rag_profile(user_id)
        if profile:
            self.current_user = profile
            self.rag_engine.clear_memory() # Start fresh conversation
            
            # Load persistent history
            self.rag_engine.memory.load_user_history(user_id)
            print(f"   • Loaded past conversation history for {profile['name']}")
            
            return True
        return False

    def set_cuisine_preference(self, preference: str):
        """Set cuisine preference"""
        if preference.lower() in ['local', 'continental', 'both']:
            self.cuisine_preference = preference.lower()
            return True
        return False

    def get_current_user_info(self) -> str:
        """Get formatted info about current user"""
        userInfo = ""
        if not self.current_user:
            userInfo = "Guest (General Advice)"
        else:
             userInfo = (f"{self.current_user['name']}\n"
                f"   Goals: {self.current_user['dietary_goal']}\n"
                f"   Restrictions: {', '.join(map(str, self.current_user['dietary_restrictions']))}")
        
        return f"{userInfo}\n   Cuisine Preference: {self.cuisine_preference.title()}"

    def query(self, question: str):
        """Process user query using RAG engine"""
        response = self.rag_engine.query(
            question=question,
            user_profile=self.current_user,
            cuisine_type=self.cuisine_preference
        )
        return response

def main():
    """Interactive Chat Interface"""
    
    print("\n" + "="*70)
    print("🇳🇬 NUTRIDINE AI - UNIFIED HEALTH ADVISOR (RAG + PERSONALIZATION)")
    print("="*70)
    print("\n All features ACTIVE:")
    print("   •  RAG Knowledge Base (Nigerian Foods + General Nutrition)")
    print("   •  User Personalization (Goals, Allergies)")
    print("   •  Smart Query Expansion & Memory")
    
    try:
        advisor = SmartNutritionAdvisor()
    except Exception as e:
        print(f"\n Error initializing system: {e}")
        print("   Please check your API keys and environment.")
        return

    print("\n" + "="*70)
    print(" READY! Ask me anything about nutrition.")
    print("="*70)
    print("Commands:")
    print("  • login <ID>   : Login as user (e.g., 'login ND-001')")
    print("  • cuisine <type>: Set preference (local, continental, both)")
    print("  • whoami       : Check current user")
    print("  • clear        : Clear conversation history")
    print("  • exit         : Quit")
    print("\n")

    while True:
        try:
            # Dynamic prompt
            user_label = advisor.current_user['name'] if advisor.current_user else "Guest"
            query = input(f"\n ({user_label}) Ask: ").strip()
            
            if not query:
                continue
            
            # Application Commands
            if query.lower() in ('exit', 'quit'):
                print("\n👋 Stay healthy! Goodbye!\n")
                break
                
            if query.lower().startswith('login '):
                user_id = query.split(' ', 1)[1].strip()
                if advisor.login(user_id):
                    print(f"\n Logged in as: {advisor.get_current_user_info()}")
                else:
                    print(f"\n User '{user_id}' not found.")
                continue
            
            if query.lower().startswith('cuisine '):
                pref = query.split(' ', 1)[1].strip()
                if advisor.set_cuisine_preference(pref):
                    print(f"\n Cuisine preference set to: {pref.title()}")
                else:
                    print(f"\n Invalid cuisine type. Use: local, continental, both")
                continue
                
            if query.lower() == 'whoami':
                print(f"\n Current User: {advisor.get_current_user_info()}")
                continue
                
            if query.lower() == 'clear':
                advisor.rag_engine.clear_memory()
                print("\n Conversation memory cleared.")
                continue

            # Process Query
            print("\n Thinking...", end="", flush=True)
            result = advisor.query(query)
            print("\r" + " "*50 + "\r", end="") # Clear loading
            
            # Display Answer
            print("="*70)
            print(" Nutridine Advisor:")
            print("="*70)
            print(f"\n{result.answer}\n")
            
            # Display Sources (if RAG used)
            if result.retrieved_docs:
                print("-"*70)
                print(f" Sources ({len(result.retrieved_docs)}):")
                sources = set()
                for doc in result.retrieved_docs:
                    meta = doc.get('metadata', {})
                    src = meta.get('title') or meta.get('source') or "Unknown"
                    sources.add(src)
                
                for src in list(sources)[:3]: # Show top 3 unique sources
                    print(f"   • {src}")
            print("="*70)

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n An error occurred: {e}")

if __name__ == "__main__":
    main()
