import certifi
import ssl
import json
import os
from collections import defaultdict
import asyncio
from typing import Dict, List, Optional, Any, Union
import base64

from advisor_utils import load_yaml_config, PROMPT_CONFIG_PATH, APP_CONFIG_PATH, load_env
import yaml
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
# Use local ingest logic
from vector_db_ingest import NutritionVectorDB

# ============================================================================
# RAG CONFIGURATION & DATA MODELS
# ============================================================================

@dataclass
class RetrievalConfig:
    """Configuration for document retrieval"""
    n_results: int = 10
    threshold: float = 0.5
    use_query_expansion: bool = True
    
@dataclass
class ConversationTurn:
    """A single conversation turn"""
    question: str
    answer: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'question': self.question,
            'answer': self.answer,
            'timestamp': self.timestamp,
            'metadata': self.metadata
        }

# ============================================================================
# RAG HELPER CLASSES (Internal)
# ============================================================================

class ConversationMemoryManager:
    """Manages conversation history with smart context selection"""
    
    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.history: List[ConversationTurn] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def add_turn(self, question: str, answer: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a conversation turn"""
        turn = ConversationTurn(question=question, answer=answer, metadata=metadata or {})
        self.history.append(turn)
        if len(self.history) > self.max_turns:
            self.history = self.history[-self.max_turns:]
            
    def get_context(self, current_query: Optional[str] = None) -> str:
        """Get formatted conversation context"""
        if not self.history:
            return ""
        
        # Simple recent history for now
        formatted = "\n=== CONVERSATION HISTORY ===\n"
        for i, turn in enumerate(self.history[-self.max_turns:], 1):
            formatted += f"User: {turn.question}\n"
            formatted += f"Advisor: {turn.answer[:300]}...\n"
        formatted += "=== END HISTORY ===\n"
        return formatted
        
    def clear(self):
        self.history = []

class NutritionDocumentRetriever:
    """Internal retriever for Nigerian food context"""
    
    def __init__(self, vector_db: NutritionVectorDB, config: RetrievalConfig):
        self.vector_db = vector_db
        self.config = config
        
    def retrieve(self, query: str, user_profile: Optional[Dict] = None) -> List[Dict]:
        """Retrieve relevant documents"""
        # 1. Query Expansion (Simple)
        queries = [query]
        if user_profile and user_profile.get('dietary_preferences'):
            # biased expansion toward preference
            prefs = ", ".join(user_profile.get('dietary_preferences', []))
            queries.append(f"{query} {prefs}")
            
        all_docs = []
        seen_ids = set()
        
        for q in queries:
            results = self.vector_db.query(q, n_results=self.config.n_results)
            for doc in results:
                # Deduplicate
                content_hash = hash(doc['content'][:50])
                if content_hash not in seen_ids:
                    all_docs.append(doc)
                    seen_ids.add(content_hash)
        
        # Sort by distance/relevance if available, or just keep top N
        return all_docs[:self.config.n_results]


# ============================================================================
# USER PROFILE LOADER
# ============================================================================

class UserProfileLoader:
    """Load and adapt enhanced user profiles for RAG engine"""
    
    def __init__(self, users_file_path: Optional[Path] = None):
        if users_file_path is None:
            # Use the enhanced profiles from db_users_profiles.json
            self.users_file_path = Path(__file__).parent / "data" / "db_users_profiles.json"
        else:
            self.users_file_path = users_file_path
        
        self.users = self._load_users()
    
    def _load_users(self) -> Dict[str, Dict[str, Any]]:
        """Load users from JSON file"""
        if not self.users_file_path.exists():
            print(f"Warning: User file not found: {self.users_file_path}")
            return {}
            
        try:
            with open(self.users_file_path, 'r', encoding='utf-8') as f:
                users_list = json.load(f)
                return {u['user_id']: u for u in users_list}
        except Exception as e:
            print(f"Error loading users: {e}")
            return {}
    
    def get_rag_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get enhanced user profile adapted for RAG engine.
        Exposes full profile schema including calculated needs, allergen details,
        regional cuisines, and dietary preference specifics.
        """
        user = self.users.get(user_id)
        if not user:
            return None
            
        health = user.get('health_profile', {})
        location = user.get('location', {})
        dietary_restrictions = user.get('dietary_restrictions', {})
        
        # Extract allergen details with hidden sources and alternatives
        allergen_details = []
        for allergy in health.get('food_allergies', []):
            allergen_details.append({
                'allergen': allergy.get('allergen'),
                'severity': allergy.get('severity'),
                'specific_types': allergy.get('specific_types', []),
                'hidden_sources': allergy.get('hidden_sources', []),
                'safe_alternatives': allergy.get('safe_alternatives', []),
                'cross_contamination_risk': allergy.get('cross_contamination_risk', 'unknown')
            })
        
        # Get calculated nutritional needs
        calculated_needs = health.get('calculated_needs', {})
        target_macros = calculated_needs.get('target_macros', {})
        
        # Build comprehensive RAG profile
        rag_profile = {
            # Basic Info
            'user_id': user.get('user_id'),
            'name': f"{user.get('first_name')} {user.get('last_name')}",
            'age': health.get('age'),
            'gender': health.get('gender'),
            
            # Location & Regional Context
            'location': f"{location.get('city')}, {location.get('state')}, {location.get('country')}",
            'regional_cuisines': location.get('regional_cuisines', []),
            
            # Health Profile
            'bmi': health.get('bmi'),
            'bmi_category': health.get('bmi_category'),
            'activity_level': health.get('activity_level'),
            
            # Goals & Preferences
            'health_goals': health.get('health_goals', []),
            'dietary_goal': ", ".join(health.get('health_goals', [])),
            'dietary_preferences': health.get('dietary_preferences', []),
            'dietary_preference_details': health.get('dietary_preference_details', {}),
            
            # Restrictions
            'dietary_restrictions': dietary_restrictions,
            'medical_conditions': health.get('medical_conditions', []),
            
            # Allergies (enhanced with details)
            'allergies': allergen_details,
            'food_intolerances': health.get('food_intolerances', []),
            
            # Calculated Nutritional Needs
            'target_calories': calculated_needs.get('target_calories'),
            'target_macros': {
                'protein_g': target_macros.get('protein_g'),
                'carbs_g': target_macros.get('carbs_g'),
                'fat_g': target_macros.get('fat_g'),
                'fiber_g_min': target_macros.get('fiber_g_min')
            },
            'micronutrient_focus': calculated_needs.get('micronutrient_focus', [])
        }
        
        return rag_profile





class HealthAdvisorPromptBuilder:
    """Builder for Health Advisor prompts using YAML configuration"""
    
    def __init__(self):
        try:
            self.config = load_yaml_config(PROMPT_CONFIG_PATH)
        except Exception as e:
            print(f"Error loading prompt config: {e}")
            self.config = {}

    def _get_config_section(self, key: str) -> Dict[str, Any]:
        return self.config.get(key, {})

    def _dict_to_yaml(self, d: Dict[str, Any]) -> str:
        """Convert dict to YAML string for prompt inclusion"""
        return yaml.dump(d, default_flow_style=False, sort_keys=False)

    def build_food_analysis_prompt(self, food_item: Dict[str, Any], user_profile: Optional[Dict[str, Any]] = None, analysis_depth: str = "standard") -> str:
        config = self._get_config_section('rag_nutrition_advisor')
        role = config.get('role', 'You are a nutrition advisor.')
        guidelines = self._dict_to_yaml(config.get('safety_constraints', {}))
        output_format = self._dict_to_yaml(config.get('output_format_requirements', {}))
        
        prompt = f"""{role}

GUIDELINES:
{guidelines}

OUTPUT FORMAT:
{output_format}

TASK:
Analyze the following food item.
Analysis Depth: {analysis_depth}

User Profile:
{json.dumps(user_profile, indent=2) if user_profile else 'None'}

Food Item:
{json.dumps(food_item, indent=2)}
"""
        return prompt

    def build_diet_consultation_prompt(self, user_question: str, user_profile: Optional[Dict[str, Any]], history: List[Dict[str, str]], available_foods: Optional[List[Dict[str, Any]]] = None) -> str:
        config = self._get_config_section('rag_nutrition_advisor')
        role = config.get('role', 'You are a nutrition advisor.')
        context_integration = self._dict_to_yaml(config.get('nigerian_context_integration', {}))
        
        conversation_history = "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in history[-5:]]) if history else "None"
        
        prompt = f"""{role}

CONTEXT & GUIDELINES:
{context_integration}

User Profile:
{json.dumps(user_profile, indent=2) if user_profile else 'None'}

Available Foods (Context):
{json.dumps(available_foods, indent=2) if available_foods else 'None'}

Conversation History:
{conversation_history}

User Question: {user_question}
"""
        return prompt

    def build_meal_plan_prompt(self, recommended_items: List[Dict[str, Any]], user_profile: Dict[str, Any], timeframe: str = "daily") -> str:
        config = self._get_config_section('meal_planning_specialist')
        role = config.get('role', 'You are a meal planning specialist.')
        principles = self._dict_to_yaml(config.get('meal_planning_principles', {}))
        structure = self._dict_to_yaml(config.get('nigerian_meal_structure', {}))
        
        prompt = f"""{role}

MEAL PLANNING PRINCIPLES:
{principles}

MEAL STRUCTURE:
{structure}

Task: Generate a {timeframe} meal plan advice based on the following recommended items.

User Profile:
{json.dumps(user_profile, indent=2) if user_profile else 'None'}

Recommended Items:
{json.dumps(recommended_items, indent=2)}
"""
        return prompt

    def build_nutrition_comparison_prompt(self, items_to_compare: List[Dict[str, Any]], comparison_criteria: Optional[List[str]] = None, user_profile: Optional[Dict[str, Any]] = None) -> str:
        config = self._get_config_section('rag_nutrition_advisor')
        role = config.get('role', 'You are a nutrition advisor.')
        
        prompt = f"""{role}

Task: Compare the following food items.
Criteria: {comparison_criteria if comparison_criteria else 'General nutritional value and health benefits'}

User Profile:
{json.dumps(user_profile, indent=2) if user_profile else 'None'}

Items to Compare:
{json.dumps(items_to_compare, indent=2)}
"""
        return prompt

    def build_allergen_check_prompt(self, food_item: Dict[str, Any], user_allergies: List[str], severity_level: str = "strict") -> str:
        config = self._get_config_section('allergen_safety_specialist')
        role = config.get('role', 'You are an allergen safety specialist.')
        protocol = self._dict_to_yaml(config.get('critical_allergen_protocol', {}))
        
        prompt = f"""{role}

PROTOCOL:
{protocol}

Task: Check the following food item for allergens.
User Allergies: {json.dumps(user_allergies)}
Severity Level: {severity_level}

Food Item:
{json.dumps(food_item, indent=2)}
"""
        return prompt


class HealthAdvisor:
    """Enhanced AI Health Advisor with RAG, Vision, and dynamic prompts"""
    
    def __init__(self, use_groq=True, use_gemini=True):
        """
        Initialize the AI Health Advisor
        """
        # Load Main Application Config
        try:
            self.app_config = load_yaml_config(APP_CONFIG_PATH)
            print("Configuration loaded from config.yaml")
        except Exception as e:
            print(f"Warning: Failed to load config.yaml: {e}")
            self.app_config = {}

        # LLM Configuration from config.yaml
        llm_config = self.app_config.get('llm', {})
        self.llm_provider = llm_config.get('provider', 'gemini').lower()
        self.llm_model = llm_config.get('model', 'gemini-3-flash')
        self.llm_temperature = llm_config.get('temperature', 0.3)
        self.llm_max_tokens = llm_config.get('max_tokens', 2048)
        
        # Override flags based on provider if not explicitly forced, 
        # but keep flexibility to use others if keys present
        self.use_groq = use_groq and (self.llm_provider == 'groq' or os.getenv('GROQ_API_KEY'))
        self.use_gemini = use_gemini and (self.llm_provider == 'gemini' or os.getenv('GEMINI_API_KEY'))
        
        self.groq_api_key = os.getenv('GROQ_API_KEY', '')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', '')
        
        # Create SSL context
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        # Initialize prompt builder
        self.prompt_builder = HealthAdvisorPromptBuilder()
        
        # Initialize Local RAG Components
        try:
            # Initialize core vector DB
            self.vector_db = NutritionVectorDB()
            self.vector_db.initialize_db()
            
            # Initialize Retriever and Memory
            self.retrieval_config = RetrievalConfig()
            self.retriever = NutritionDocumentRetriever(self.vector_db, self.retrieval_config)
            self.memory = ConversationMemoryManager()
            
            print("Local RAG Components initialized successfully")
        except Exception as e:
            print(f"Warning: Failed to initialize RAG Components: {e}")
            self.vector_db = None
        
        # Conversation history
        self.conversation_history: Dict[str, List[Dict[str, str]]] = {}
        
        # Fallback knowledge base
        self.nutrition_database = self._load_nutrition_knowledge()
        self.dietary_benefits = self._load_dietary_benefits()
        
        # Initialize Restaurant Analyzer for location-based recommendations
        try:
            import sys
            sys.path.insert(0, str(Path(__file__).parent.parent.parent))
            from restaurant_analyzer import RestaurantAnalyzer, LocationQuery
            self.restaurant_analyzer = RestaurantAnalyzer()
            self.LocationQuery = LocationQuery
            print("RestaurantAnalyzer integrated successfully")
        except Exception as e:
            print(f"Warning: RestaurantAnalyzer not available: {e}")
            self.restaurant_analyzer = None
            self.LocationQuery = None
    
    def _load_nutrition_knowledge(self) -> Dict:
        """Load nutrition knowledge base"""
        return {
            'protein': {
                'benefits': ['Builds tissues', 'Supports muscle', 'Boosts immunity'],
                'daily_recommendation': {'min': 50, 'max': 175, 'unit': 'g'}
            },
            'carbs': {
                'benefits': ['Energy source', 'Brain function', 'Digestive health'],
                'daily_recommendation': {'min': 225, 'max': 325, 'unit': 'g'}
            },
            'fat': {
                'benefits': ['Cell growth', 'Organ protection', 'Vitamin absorption'],
                'daily_recommendation': {'min': 44, 'max': 78, 'unit': 'g'}
            }
        }
    
    def _load_dietary_benefits(self) -> Dict:
        """Load benefits of different dietary patterns"""
        return {
            'vegetarian': {'benefits': ['Heart health', 'Weight management']},
            'vegan': {'benefits': ['Chronic disease risk reduction', 'Digestive health']},
            'keto': {'benefits': ['Weight loss', 'Blood sugar control']},
            'pescatarian': {'benefits': ['Omega-3s', 'High protein']},
            'gluten-free': {'benefits': ['Celiac management', 'Reduced inflammation']}
        }
    
    # ==========================================================================
    # RESTAURANT ANALYZER INTEGRATION
    # ==========================================================================
    
    def get_restaurant_recommendations(
        self, 
        user_id: str, 
        latitude: float = 9.0765, 
        longitude: float = 7.3986,
        neighborhood: Optional[str] = None,
        max_distance_km: float = 10.0,
        top_n: int = 10
    ) -> Dict[str, Any]:
        """
        Get restaurant recommendations based on user health profile and location.
        
        Args:
            user_id: User ID (ND-format)
            latitude: User's latitude (default: Abuja)
            longitude: User's longitude (default: Abuja)
            neighborhood: Optional neighborhood filter
            max_distance_km: Maximum distance in km
            top_n: Number of recommendations
            
        Returns:
            Dict with restaurant recommendations and health context
        """
        if not self.restaurant_analyzer:
            return {"error": "RestaurantAnalyzer not available", "recommendations": []}
        
        location = self.LocationQuery(
            latitude=latitude,
            longitude=longitude,
            neighborhood=neighborhood,
            max_distance_km=max_distance_km
        )
        
        result = self.restaurant_analyzer.recommend_restaurants(user_id, location, top_n)
        
        # Add health context
        if "error" not in result:
            user_profile = self.restaurant_analyzer.get_user_profile(user_id)
            if user_profile:
                health_profile = user_profile.get("health_profile", {})
                result["health_context"] = {
                    "health_goals": health_profile.get("health_goals", []),
                    "dietary_preferences": health_profile.get("dietary_preferences", []),
                    "bmi_category": health_profile.get("bmi_category")
                }
        
        return result
    
    def get_cuisine_suggestions(
        self, 
        user_id: str, 
        time_hour: Optional[int] = None,
        day_of_week: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get cuisine suggestions based on time, day, and user preferences.
        
        Args:
            user_id: User ID (ND-format)
            time_hour: Hour override (0-23)
            day_of_week: Day override (e.g., 'saturday')
            
        Returns:
            Dict with cuisine recommendations
        """
        if not self.restaurant_analyzer:
            return {"error": "RestaurantAnalyzer not available", "cuisines": []}
        
        return self.restaurant_analyzer.recommend_cuisine_by_time(
            user_id=user_id,
            time_override=time_hour,
            day_override=day_of_week
        )
    
    def analyze_restaurant_menu(
        self, 
        restaurant_name: str, 
        user_id: str
    ) -> Dict[str, Any]:
        """
        Analyze a restaurant's menu for user's health needs.
        
        Args:
            restaurant_name: Name of the restaurant
            user_id: User ID (ND-format)
            
        Returns:
            Dict with safe/caution/avoid categorized items
        """
        if not self.restaurant_analyzer:
            return {"error": "RestaurantAnalyzer not available"}
        
        return self.restaurant_analyzer.analyze_menu_for_user(restaurant_name, user_id)
    
    async def analyze_food_item(self, food_item: Dict[str, Any], user_profile: Optional[Dict[str, Any]] = None, analysis_depth: str = "standard") -> Dict[str, Any]:
        """Analyze a food item using AI"""
        if not isinstance(food_item, dict):
            raise ValueError("food_item must be a dictionary")
        
        prompt = self.prompt_builder.build_food_analysis_prompt(food_item, user_profile, analysis_depth)
        
        analysis = {
            'food_name': food_item.get('name', 'Unknown'),
            'ai_insights': {},
            'nutritional_highlights': [],
            'health_score': 0,
            'recommendations': [],
            'analysis_source': []
        }
        
        tasks = []
        if self.use_groq and self.groq_api_key:
            tasks.append(('groq', self._call_groq_api(prompt)))
        if self.use_gemini and self.gemini_api_key:
            tasks.append(('gemini', self._call_gemini_api(prompt)))
        
        if tasks:
            results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
            for (provider, _), result in zip(tasks, results):
                if result and not isinstance(result, Exception):
                    analysis['ai_insights'][provider] = result
                    analysis['analysis_source'].append(provider)
        
        local_results = self._local_analysis(food_item, user_profile)
        analysis.update({
            'nutritional_highlights': local_results.get('nutritional_highlights', []),
            'health_score': local_results.get('health_score', 0),
            'health_benefits': local_results.get('health_benefits', []),
            'considerations': local_results.get('considerations', [])
        })
        
        if not analysis['analysis_source']:
            analysis['analysis_source'].append('local')
        
        return analysis

    async def analyze_food_image(self, image_data: bytes, mime_type: str, user_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze a food image using Gemini Vision
        
        Args:
            image_data: Raw image bytes
            mime_type: Image MIME type (e.g., 'image/jpeg')
            user_profile: Optional user profile
            
        Returns:
            Analysis of the food in the image
        """
        if not self.use_gemini or not self.gemini_api_key:
            # Fallback simulation for demo purposes
            print("Warning: Gemini API key missing. Using simulated image analysis.")
            return {
                "food_name": "Jollof Rice",
                "estimated_calories": 450,
                "macros": {
                    "protein": 35,
                    "carbs": 12,
                    "fat": 28
                },
                "health_score": 88,
                "benefits": [
                    "High in Omega-3 fatty acids",
                    "Excellent source of high-quality protein",
                    "Rich in vitamins and minerals"
                ],
                "concerns": [
                    "Contains fish (common allergen)"
                ],
                "note": "Simulated analysis (API key missing)"
            }

        # Construct prompt for vision analysis
        profile_context = ""
        if user_profile:
            profile_context = f"\nUser Profile: {json.dumps(user_profile, indent=2)}"
            
        prompt = f"""
        Analyze this food image as an expert nutritionist.
        1. Identify the food items present.
        2. Estimate the nutritional content (calories, macros).
        3. Provide a health score (0-100) based on the user's profile (if provided).
        4. List key health benefits and any concerns (e.g., allergens, high sugar).
        
        {profile_context}
        
        Format the response as JSON with keys: 
        food_name, estimated_calories, macros (protein, carbs, fat), health_score, benefits, concerns.
        """
        
        try:
            # Call Gemini Vision
            response_text = await self._call_gemini_vision_api(prompt, image_data, mime_type)
            
            if not response_text:
                raise Exception("Empty response from Gemini Vision API")
            
            # Parse JSON from response
            try:
                # Clean up markdown code blocks if present
                clean_text = response_text.replace('```json', '').replace('```', '').strip()
                analysis = json.loads(clean_text)
                return analysis
            except json.JSONDecodeError:
                return {
                    "raw_analysis": response_text,
                    "note": "Could not parse structured data from AI response"
                }
                
        except Exception as e:
            print(f"Error analyzing food image: {e}")
            # Fallback on error
            return {
                "food_name": "Detected Food Item",
                "estimated_calories": 0,
                "macros": {"protein": 0, "carbs": 0, "fat": 0},
                "health_score": 50,
                "benefits": ["Unable to analyze specific benefits"],
                "concerns": ["Analysis failed"],
                "error": str(e)
            }

    def _is_greeting(self, question: str) -> bool:
        """Check if the query is a simple greeting"""
        greetings = {'hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'thanks', 'thank you'}
        cleaned = question.lower().strip(r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~""")
        return cleaned in greetings or (len(cleaned.split()) < 3 and any(g in cleaned for g in greetings))

    async def chat_consultation(self, user_question: str, user_profile: Optional[Dict[str, Any]] = None, session_id: str = "default", available_foods: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Interactive diet consultation chat with RAG System"""
        
        # 0. Greeting Check (Fast Path)
        if self._is_greeting(user_question):
            name = user_profile.get('name', 'User') if user_profile else 'User'
            return {
                'question': user_question,
                'answer': f"Hello {name}, welcome to the Nutridine AI Nutrition Advisor. I'm excited to help you achieve your health goals through culturally appropriate and scientifically sound advice, tailored to your love for Nigerian and (or) continental cuisine. What aspect of Nigerian cuisine would you like to explore further? Are you looking for recipe suggestions, nutritional advice, or guidance on meal planning? I'm here to help.",
                'ai_responses': {'system': 'greeting'},
                'source': ['greeting_fast_path'],
                'session_id': session_id,
                'rag_used': False
            }

        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        # 1. Safety Check (Allergen Context)
        safety_context = ""
        if user_profile and user_profile.get('allergies'):
            allergies = user_profile['allergies']
            safety_context = f"\n⚠️ CRITICAL SAFETY: User has allergies: {allergies}. CHECK ALL INGREDIENTS."

        # 2. Memory Context
        memory_context = self.memory.get_context(user_question)

        # 3. Retrieval (Nigerian Food Context)
        rag_context = ""
        retrieved_docs = []
        if self.vector_db:
            try:
                retrieved_docs = self.retriever.retrieve(user_question, user_profile)
                if retrieved_docs:
                    rag_context = "\n=== NIGERIAN FOOD DATABASE ===\n"
                    for doc in retrieved_docs:
                        rag_context += f"- {doc['metadata']['title']}: {doc['content'][:200]}...\n"
                    rag_context += "=== END DATABASE ===\n"
            except Exception as e:
                print(f"Retrieval error: {e}")

        # 4. Prompt Construction (Unified)
        base_prompt = self.prompt_builder.build_diet_consultation_prompt(
            user_question, 
            user_profile, 
            self.conversation_history[session_id], # Legacy history usage
            available_foods
        )
        
        # Combine all contexts
        full_prompt = (
            f"{base_prompt}\n"
            f"{safety_context}\n"
            f"{memory_context}\n"
            f"{rag_context}\n"
            f"USER QUESTION: {user_question}\n"
            f"Provide a comprehensive, personalized response. If providing food options, prioritize the Nigerian Food Database items."
        )

        response = {
            'question': user_question,
            'answer': None,
            'ai_responses': {},
            'source': [],
            'session_id': session_id,
            'rag_used': bool(retrieved_docs) or bool(rag_context)
        }
        
        # 5. Parallel LLM Generation (Multi-LLM Strategy)
        tasks = []
        if self.use_groq and self.groq_api_key:
            tasks.append(('groq', self._call_groq_api(full_prompt)))
        if self.use_gemini and self.gemini_api_key:
            tasks.append(('gemini', self._call_gemini_api(full_prompt)))
        
        # Add fallback if no API keys (for testing/graceful degradation)
        if not tasks:
             response['answer'] = self._generate_fallback_answer(user_question, user_profile)
             response['source'].append('local_fallback')
             return response

        results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
        
        combined_answer = ""
        for (provider, _), result in zip(tasks, results):
            if result and not isinstance(result, Exception):
                response['ai_responses'][provider] = result
                response['source'].append(provider)
                
                # Simple logic: If we have multiple, maybe use Gemini for 'deep' answer or just the first successful one
                # For now, default to the first successful one as the main 'answer'
                if response['answer'] is None:
                    response['answer'] = result
        
        # Update Memory
        if response['answer']:
            self.memory.add_turn(user_question, response['answer'])
            
            # Sync to legacy history too
            history = self.conversation_history[session_id]
            history.append({'role': 'user', 'content': user_question})
            history.append({'role': 'assistant', 'content': response['answer']})
            if len(history) > 20:
                self.conversation_history[session_id] = history[-20:]
        
        return response

    # ... (Keep existing methods: generate_meal_plan_advice, compare_foods, check_allergens, clear_conversation) ...
    # ... (Keep existing helper methods: _local_analysis, _analyze_nutrition, etc.) ...

    async def _call_groq_api(self, prompt: str, system_prompt: Optional[str] = None) -> Optional[str]:
        """Call Groq API"""
        try:
            import aiohttp
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.groq_api_key}", "Content-Type": "application/json"}
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            # Use config model if it looks like a Groq model, else fallback to default for reliability
            model = self.llm_model if "llama" in self.llm_model or "mixtral" in self.llm_model or "gemma" in self.llm_model else "llama-3.3-70b-versatile"
            payload = {"model": model, "messages": messages, "temperature": self.llm_temperature, "max_tokens": self.llm_max_tokens}
            
            connector = aiohttp.TCPConnector(ssl=self.ssl_context)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
        except Exception as e:
            print(f"Groq API error: {e}")
        return None

    async def _call_gemini_api(self, prompt: str) -> Optional[str]:
        """Call Gemini API"""
        try:
            import aiohttp
            import aiohttp
            # Use model from config, ensuring it fits the URL structure
            model_name = self.llm_model if "gemini" in self.llm_model else "gemini-2.5-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.gemini_api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": self.llm_temperature,
                    "maxOutputTokens": self.llm_max_tokens
                }
            }
            
            connector = aiohttp.TCPConnector(ssl=self.ssl_context)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            print(f"Gemini API error: {e}")
        return None

    async def _call_gemini_vision_api(self, prompt: str, image_data: bytes, mime_type: str) -> Optional[str]:
        """Call Gemini API with Image"""
        try:
            import aiohttp
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3:generateContent?key={self.gemini_api_key}"
            
            # Encode image to base64
            b64_image = base64.b64encode(image_data).decode('utf-8')
            
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": b64_image
                            }
                        }
                    ]
                }]
            }
            
            connector = aiohttp.TCPConnector(ssl=self.ssl_context)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['candidates'][0]['content']['parts'][0]['text']
                    else:
                        print(f"Gemini Vision error: {await response.text()}")
        except Exception as e:
            print(f"Gemini Vision exception: {e}")
        return None

    # ... (Keep existing methods: _local_analysis, _analyze_nutrition, etc.) ...
    def _local_analysis(self, food_item: Dict, user_profile: Optional[Dict] = None) -> Dict[str, Any]:
        """Fallback local analysis"""
        nutrition = food_item.get('nutrition', {})
        dietary_tags = food_item.get('dietary_tags', [])
        
        analysis = {
            'nutritional_highlights': self._analyze_nutrition(nutrition),
            'health_benefits': [],
            'considerations': [],
            'health_score': self._calculate_health_score(food_item, user_profile)
        }
        
        # Add dietary benefits
        for tag in dietary_tags:
            tag_lower = tag.lower()
            if tag_lower in self.dietary_benefits:
                benefits = self.dietary_benefits[tag_lower]['benefits'][:2]
                analysis['health_benefits'].extend(benefits)
        
        return analysis
    
    def _analyze_nutrition(self, nutrition: Dict) -> List[str]:
        """Analyze nutritional content"""
        highlights = []
        
        calories = nutrition.get('calories', 0)
        protein = nutrition.get('protein', 0)
        carbs = nutrition.get('carbs', 0)
        fat = nutrition.get('fat', 0)
        fiber = nutrition.get('fiber', 0)
        
        if protein >= 25:
            highlights.append(f"High protein ({protein}g) - excellent for muscle health")
        
        if calories < 300:
            highlights.append(f"Low calorie ({calories} kcal) - great for weight management")
        
        if carbs < 15:
            highlights.append(f"Low carb ({carbs}g) - suitable for keto/low-carb diets")
        
        if fat >= 15 and carbs < 30:
            highlights.append(f"High fat, low carb - supports ketogenic diet")
        
        if fiber >= 8:
            highlights.append(f"High fiber ({fiber}g) - excellent for digestive health")
        
        return highlights
    
    def _calculate_health_score(self, food_item: Dict, user_profile: Optional[Dict] = None) -> int:
        """Calculate health score (0-100)"""
        score = 50
        nutrition = food_item.get('nutrition', {})
        
        protein = nutrition.get('protein', 0)
        if protein >= 30:
            score += 20
        elif protein >= 20:
            score += 15
        
        calories = nutrition.get('calories', 0)
        if 300 <= calories <= 600:
            score += 10
        
        carbs = nutrition.get('carbs', 0)
        if carbs < 20:
            score += 10
        
        fiber = nutrition.get('fiber', 0)
        if fiber >= 8:
            score += 10
        
        return min(100, max(0, score))
    
    def _assess_nutritional_balance(self, total_nutrition: Dict) -> Dict[str, Any]:
        """Assess nutritional balance"""
        protein = total_nutrition.get('protein', 0)
        carbs = total_nutrition.get('carbs', 0)
        fat = total_nutrition.get('fat', 0)
        
        total_calories = protein * 4 + carbs * 4 + fat * 9
        
        if total_calories == 0:
            return {
                'balanced': False,
                'message': 'Insufficient nutritional data',
                'protein_pct': 0,
                'carbs_pct': 0,
                'fat_pct': 0
            }
        
        protein_pct = (protein * 4 / total_calories) * 100
        carbs_pct = (carbs * 4 / total_calories) * 100
        fat_pct = (fat * 9 / total_calories) * 100
        
        balanced = (10 <= protein_pct <= 35 and 
                   45 <= carbs_pct <= 65 and 
                   20 <= fat_pct <= 35)
        
        return {
            'balanced': balanced,
            'protein_pct': round(protein_pct, 1),
            'carbs_pct': round(carbs_pct, 1),
            'fat_pct': round(fat_pct, 1),
            'message': 'Well-balanced macros' if balanced else 'Consider balancing macronutrients'
        }
    
    def _generate_fallback_tips(self, user_profile: Dict) -> List[str]:
        """Generate fallback tips"""
        return [
            "Stay hydrated - drink at least 8 glasses of water daily",
            "Include a variety of colorful vegetables for diverse nutrients",
            "Practice portion control for better weight management"
        ]
    
    def _generate_fallback_answer(self, question: str, user_profile: Optional[Dict]) -> str:
        """Generate fallback answer for chat"""
        return (
            f"I understand you're asking about: '{question}'. "
            "While I'm currently operating in offline mode, I recommend consulting "
            "with a registered dietitian for personalized nutrition advice. "
            "For general nutrition information, reputable sources include the USDA, "
            "Academy of Nutrition and Dietetics, and your healthcare provider."
        )
    
    def _local_comparison(self, items: List[Dict]) -> Dict[str, Any]:
        """Local comparison of food items"""
        comparison = {}
        for item in items:
            name = item.get('name', 'Unknown')
            nutrition = item.get('nutrition', {})
            comparison[name] = {
                'calories': nutrition.get('calories', 0),
                'protein': nutrition.get('protein', 0),
                'health_score': self._calculate_health_score(item)
            }
        return comparison
    
    def _local_allergen_check(self, food_item: Dict, user_allergies: List[str]) -> Dict[str, Any]:
        """Local allergen safety check"""
        ingredients = [ing.lower() for ing in food_item.get('ingredients', [])]
        allergen_matches = []
        
        for allergy in user_allergies:
            if any(allergy.lower() in ingredient for ingredient in ingredients):
                allergen_matches.append(allergy)
        
        return {
            'verdict': 'UNSAFE' if allergen_matches else 'UNCERTAIN',
            'found_allergens': allergen_matches,
            'warning': f" Contains: {', '.join(allergen_matches)}" if allergen_matches else "Unable to verify all ingredients"
        }

    async def generate_meal_plan_advice(self, recommended_items: List[Dict], user_profile: Dict, timeframe: str = "daily") -> Dict[str, Any]:
        """Generate comprehensive advice for recommended meals"""
        if not isinstance(recommended_items, list) or not recommended_items:
            return {'overall_balance': {'balanced': False, 'message': 'No items'}, 'health_tips': []}
        
        prompt = self.prompt_builder.build_meal_plan_prompt(recommended_items, user_profile, timeframe)
        
        # Calculate aggregate nutrition
        total_nutrition = defaultdict(float)
        for item in recommended_items:
            nutrition = item.get('nutrition', {})
            for nutrient, value in nutrition.items():
                try:
                    total_nutrition[nutrient] += float(value)
                except (ValueError, TypeError):
                    continue
        
        advice = {
            'overall_balance': self._assess_nutritional_balance(total_nutrition),
            'ai_recommendations': {},
            'health_tips': [],
            'analysis_source': []
        }
        
        tasks = []
        if self.use_groq and self.groq_api_key:
            tasks.append(('groq', self._call_groq_api(prompt)))
        if self.use_gemini and self.gemini_api_key:
            tasks.append(('gemini', self._call_gemini_api(prompt)))
        
        if tasks:
            results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
            for (provider, _), result in zip(tasks, results):
                if result and not isinstance(result, Exception):
                    advice['ai_recommendations'][provider] = result
                    advice['analysis_source'].append(provider)
        
        advice['health_tips'] = self._generate_fallback_tips(user_profile)
        if not advice['analysis_source']:
            advice['analysis_source'].append('local')
        
        return advice

    async def compare_foods(self, items_to_compare: List[Dict[str, Any]], comparison_criteria: Optional[List[str]] = None, user_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compare multiple food items"""
        if len(items_to_compare) < 2:
            raise ValueError("Need at least 2 items to compare")
        
        prompt = self.prompt_builder.build_nutrition_comparison_prompt(items_to_compare, comparison_criteria, user_profile)
        
        comparison = {
            'items': [item.get('name', 'Unknown') for item in items_to_compare],
            'ai_comparison': {},
            'local_comparison': self._local_comparison(items_to_compare),
            'source': []
        }
        
        tasks = []
        if self.use_groq and self.groq_api_key:
            tasks.append(('groq', self._call_groq_api(prompt)))
        if self.use_gemini and self.gemini_api_key:
            tasks.append(('gemini', self._call_gemini_api(prompt)))
        
        if tasks:
            results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
            for (provider, _), result in zip(tasks, results):
                if result and not isinstance(result, Exception):
                    comparison['ai_comparison'][provider] = result
                    comparison['source'].append(provider)
        
        if not comparison['source']:
            comparison['source'].append('local')
        
        return comparison

    async def check_allergens(self, food_item: Dict[str, Any], user_allergies: List[str], severity_level: str = "strict") -> Dict[str, Any]:
        """Check allergens"""
        prompt = self.prompt_builder.build_allergen_check_prompt(food_item, user_allergies, severity_level)
        
        safety_check = {
            'food_name': food_item.get('name', 'Unknown'),
            'allergens_checked': user_allergies,
            'verdict': None,
            'ai_analysis': {},
            'local_check': self._local_allergen_check(food_item, user_allergies),
            'source': []
        }
        
        tasks = []
        if self.use_groq and self.groq_api_key:
            tasks.append(('groq', self._call_groq_api(prompt)))
        if self.use_gemini and self.gemini_api_key:
            tasks.append(('gemini', self._call_gemini_api(prompt)))
        
        if tasks:
            results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
            for (provider, _), result in zip(tasks, results):
                if result and not isinstance(result, Exception):
                    safety_check['ai_analysis'][provider] = result
                    safety_check['source'].append(provider)
        
        safety_check['verdict'] = safety_check['local_check']['verdict']
        if not safety_check['source']:
            safety_check['source'].append('local')
        
        return safety_check

    def clear_conversation(self, session_id: str = "default") -> bool:
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
            return True
        return False

# Synchronous wrapper (Updated to include new methods if needed, though mostly used for legacy)
class HealthAdvisorV2:
    def __init__(self, use_groq=True, use_gemini=True):
        self.ai_advisor = HealthAdvisor(use_groq=use_groq, use_gemini=use_gemini)
        self._loop = None

    def _get_event_loop(self):
        if self._loop is None or self._loop.is_closed():
            try:
                self._loop = asyncio.get_event_loop()
                if self._loop.is_closed():
                    raise RuntimeError("Event loop is closed")
            except RuntimeError:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
        return self._loop

    def analyze_food_item_sync(self, food_item: Dict, user_profile: Optional[Dict] = None, analysis_depth: str = "standard") -> Dict:
        loop = self._get_event_loop()
        return loop.run_until_complete(self.ai_advisor.analyze_food_item(food_item, user_profile, analysis_depth))
    
    def generate_meal_plan_advice_sync(self, recommended_items: List[Dict], user_profile: Dict, timeframe: str = "daily") -> Dict:
        loop = self._get_event_loop()
        return loop.run_until_complete(self.ai_advisor.generate_meal_plan_advice(recommended_items, user_profile, timeframe))
    
    def chat_sync(self, question: str, user_profile: Optional[Dict] = None, session_id: str = "default") -> Dict:
        loop = self._get_event_loop()
        return loop.run_until_complete(self.ai_advisor.chat_consultation(question, user_profile, session_id))
    
    def compare_foods_sync(self, items: List[Dict], criteria: Optional[List[str]] = None, user_profile: Optional[Dict] = None) -> Dict:
        loop = self._get_event_loop()
        return loop.run_until_complete(self.ai_advisor.compare_foods(items, criteria, user_profile))
    
    def check_allergens_sync(self, food_item: Dict, allergies: List[str], severity: str = "strict") -> Dict:
        loop = self._get_event_loop()
        return loop.run_until_complete(self.ai_advisor.check_allergens(food_item, allergies, severity))
    
    def clear_conversation(self, session_id: str = "default") -> bool:
        return self.ai_advisor.clear_conversation(session_id)


# ============================================================================
# INTERACTIVE CLI
# ============================================================================

async def run_interactive_cli():
    """Run an interactive CLI session with the Health Advisor"""
    print("\n" + "="*80)
    print("Nutridine AI Health Advisor")
    print("="*80)
    print("Initializing...")
    
    # Load environment variables
    load_env()
    
    advisor = HealthAdvisor()
    
    # Initialize User Loader
    user_loader = UserProfileLoader()
    current_user_profile = None
    
    # Check keys
    groq_status = " Connected" if advisor.groq_api_key else " Missing (Offline Mode)"
    gemini_status = " Connected" if advisor.gemini_api_key else " Missing (Offline Mode)"
    
    print(f"Groq API:   {groq_status}")
    print(f"Gemini API: {gemini_status}")
    
    # Instructions
    print("\n READY! Ask me anything about nutrition.")
    print("="*80)
    print("Commands:")
    print("  • login <ID>   : Login as user (e.g., 'login ND-001')")
    print("  • cuisine <type>: Set preference (local, continental, both)")
    print("  • whoami       : Check current user")
    print("  • clear        : Clear conversation history")
    print("  • exit         : Quit")
    print("="*80)
    
    session_id = "cli_session"
    
    while True:
        try:
            # Dynamic prompt
            user_label = f"({current_user_profile['name']})" if current_user_profile else "(Guest)"
            user_input = input(f"\n {user_label} Ask: ").strip()
            
            if not user_input:
                continue
            
            # --- COMMAND HANDLING ---
            
            # EXIT
            if user_input.lower() in ['exit', 'quit']:
                print("\nGoodbye! Stay healthy!\n")
                break
                
            # LOGIN
            elif user_input.lower().startswith("login "):
                user_id = user_input.split(" ")[1].strip()
                profile = user_loader.get_rag_profile(user_id)
                if profile:
                    current_user_profile = profile
                    # Clear previous context
                    advisor.clear_conversation(session_id)
                    advisor.memory.clear()
                    print(f"INFO:vector_db_rag:Conversation history cleared")
                    print(f"  • Loaded past conversation history for {profile['name']}")
                    
                    print(f"\n Logged in as: {profile['name']}")
                    print(f"   Goals: {', '.join(profile.get('health_goals', []))}")
                    
                    # Handle restrictions safely (could be list or dict)
                    restrictions = profile.get('dietary_restrictions', [])
                    if isinstance(restrictions, dict):
                        restrictions_str = ', '.join([f"{k}: {v}" for k,v in restrictions.items()])
                    else:
                        restrictions_str = ', '.join(restrictions)
                        
                    print(f"   Restrictions: {restrictions_str}")
                    print(f"   Cuisine Preference: {', '.join(profile.get('regional_cuisines', ['Both']))}")
                else:
                    print(f"\n User ID '{user_id}' not found.")
                continue
                
            # WHOAMI
            elif user_input.lower() == "whoami":
                if current_user_profile:
                    print(f"\n Current User: {current_user_profile['name']}")
                    print(f"   ID: {current_user_profile['user_id']}")
                else:
                    print("\n Guest User (No profile loaded)")
                continue

            # CLEAR
            elif user_input.lower() == "clear":
                advisor.clear_conversation(session_id)
                advisor.memory.clear()
                print("\n Conversation history cleared.")
                continue

            # --- END COMMANDS ---

            print("Thinking...", end="\r")
            
            # Get response
            response = await advisor.chat_consultation(
                user_question=user_input,
                user_profile=current_user_profile,
                session_id=session_id
            )
            
            # Clear "Thinking..."
            print(" " * 20, end="\r")
            
            # Print response
            print(f"Nutridine Advisor: {response['answer']}")
            
            if response.get('rag_used'):
                print("\n[  Context retrieved from nutrition database]")
                
        except KeyboardInterrupt:
            print("\n Goodbye! Please Stay healthy! ")
            break
        except Exception as e:
            print(f"\n Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(run_interactive_cli())
    except KeyboardInterrupt:
        pass