"""
Nutridine AI Health Advisor - Enhanced RAG Engine
Sophisticated Retrieval-Augmented Generation system for nutrition queries
with conversation memory, query expansion, and advanced retrieval strategies
"""

import os
import sys
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json

# Add the Code directory to the path so imports work from any directory
code_dir = Path(__file__).parent
sys.path.insert(0, str(code_dir))

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Import custom modules
from advisor_utils import load_yaml_config, setup_logging, get_cache_key, load_from_cache, save_to_cache, APP_CONFIG_PATH
try:
    from prompt_builder import NutridinePromptBuilder
except ImportError:
    # Fallback stub class if prompt_builder doesn't exist
    class NutridinePromptBuilder:
        """Stub class for NutridinePromptBuilder when module is not available"""
        def __init__(self, config_path: str = None):
            self.config_path = config_path
        def build_prompt(self, *args, **kwargs):
            return ""
from vector_db_ingest import NutritionVectorDB


# ============================================================================
# LOGGING SETUP
# ============================================================================

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

PROMPT_CONFIG_PATH = Path(__file__).parent / "config" / "prompt_config.yaml"
LOG_FILE = OUTPUTS_DIR / f"nutridine_rag_{datetime.now().strftime('%Y%m%d')}.log"

# Load environment
load_dotenv()
os.environ["TOKENIZERS_PARALLELISM"] = "false"


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class RetrievalConfig:
    """Configuration for document retrieval"""
    n_results: int = 15
    threshold: float = 0.5
    use_query_expansion: bool = True
    use_reranking: bool = False
    category_filter: Optional[str] = None
    max_tokens_per_doc: int = 500
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'n_results': self.n_results,
            'threshold': self.threshold,
            'use_query_expansion': self.use_query_expansion,
            'use_reranking': self.use_reranking,
            'category_filter': self.category_filter,
            'max_tokens_per_doc': self.max_tokens_per_doc
        }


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


@dataclass
class RAGResponse:
    """Structured RAG response"""
    query: str
    answer: str
    retrieved_docs: List[Dict[str, Any]]
    retrieval_method: str
    conversation_context_used: bool
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'query': self.query,
            'answer': self.answer,
            'retrieved_docs': self.retrieved_docs,
            'retrieval_method': self.retrieval_method,
            'conversation_context_used': self.conversation_context_used,
            'timestamp': self.timestamp,
            'metadata': self.metadata
        }


# ============================================================================
# USER PROFILE MANAGEMENT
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
            logger.warning(f"User file not found: {self.users_file_path}")
            return {}
            
        try:
            with open(self.users_file_path, 'r', encoding='utf-8') as f:
                users_list = json.load(f)
                return {u['user_id']: u for u in users_list}
        except Exception as e:
            logger.error(f"Error loading users: {e}")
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
    
    def get_all_user_ids(self) -> List[str]:
        """Get list of all user IDs"""
        return list(self.users.keys())


# ============================================================================
# ADVANCED DOCUMENT RETRIEVAL
# ============================================================================

class NutritionDocumentRetriever:
    """Advanced document retrieval with multiple strategies"""
    
    def __init__(self, vector_db: NutritionVectorDB, config: RetrievalConfig):
        self.vector_db = vector_db
        self.config = config
        self.retrieval_stats = {
            'total_queries': 0,
            'cache_hits': 0,
            'avg_docs_retrieved': 0
        }
    
    def retrieve_documents(self, 
                          query: str,
                          user_profile: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents using configured strategy.
        
        Args:
            query: User's question
            user_profile: Optional user profile for personalized retrieval
        
        Returns:
            List of retrieved documents with metadata
        """
        self.retrieval_stats['total_queries'] += 1
        
        # Check cache first
        cache_key = get_cache_key(f"{query}_{self.config.to_dict()}")
        cached = load_from_cache(cache_key, max_age_seconds=3600)
        if cached:
            logger.info("Retrieved documents from cache")
            self.retrieval_stats['cache_hits'] += 1
            return cached
        
        # Determine retrieval strategy
        if self.config.use_query_expansion:
            docs = self._retrieve_with_query_expansion(query, user_profile)
        else:
            docs = self._retrieve_standard(query)
        
        # Apply category filter if specified
        if self.config.category_filter:
            docs = [d for d in docs if d.get('metadata', {}).get('category') == self.config.category_filter]
        
        # Rerank if enabled
        if self.config.use_reranking:
            docs = self._rerank_documents(query, docs)
        
        # Update stats
        self.retrieval_stats['avg_docs_retrieved'] = (
            (self.retrieval_stats['avg_docs_retrieved'] * (self.retrieval_stats['total_queries'] - 1) + len(docs))
            / self.retrieval_stats['total_queries']
        )
        
        # Cache results
        save_to_cache(docs, cache_key)
        
        logger.info(f"Retrieved {len(docs)} documents for query: {query[:50]}...")
        return docs
    
    def _retrieve_standard(self, query: str) -> List[Dict[str, Any]]:
        """Standard vector similarity search"""
        logger.info("Using standard retrieval")
        
        query_embedding = self.vector_db.embed_documents([query])[0]
        
        results = self.vector_db.collection.query(
            query_embeddings=[query_embedding],
            n_results=self.config.n_results,
            include=["documents", "distances", "metadatas"]
        )
        
        # Filter by threshold and format
        docs = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                distance = results['distances'][0][i]
                if distance < self.config.threshold:
                    docs.append({
                        'content': doc[:self.config.max_tokens_per_doc],
                        'distance': distance,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {}
                    })
        
        logger.info(f"Standard retrieval found {len(docs)} documents")
        return docs
    
    def _retrieve_with_query_expansion(self, 
                                       query: str,
                                       user_profile: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve documents using query expansion for comprehensive coverage.
        Particularly useful for broad questions about nutrition topics.
        """
        logger.info("Using query expansion retrieval")
        
        # Detect if this is a broad query
        normalized_query = query.lower().strip()
        
        broad_keywords = [
            "all", "list", "what are", "tell me about", "give me",
            "complete", "comprehensive", "overview", "everything about"
        ]
        
        is_broad_query = any(keyword in normalized_query for keyword in broad_keywords)
        
        if is_broad_query:
            logger.info("Detected broad query - expanding search")
            expanded_queries = self._generate_expanded_queries(query, user_profile)
        else:
            expanded_queries = [query]
        
        # Retrieve documents for all expanded queries
        all_docs = []
        seen_content = set()
        
        for expanded_query in expanded_queries:
            docs = self._retrieve_standard(expanded_query)
            
            for doc in docs:
                content_hash = hash(doc['content'][:200])  # Avoid exact duplicates
                if content_hash not in seen_content:
                    all_docs.append(doc)
                    seen_content.add(content_hash)
        
        # Sort by distance (relevance)
        all_docs.sort(key=lambda x: x['distance'])
        
        # Limit to n_results
        all_docs = all_docs[:self.config.n_results]
        
        logger.info(f"Query expansion retrieved {len(all_docs)} unique documents")
        return all_docs
    
    def _generate_expanded_queries(self, 
                                   query: str,
                                   user_profile: Optional[Dict[str, Any]] = None) -> List[str]:
        """
        Generate multiple query variations for better coverage.
        
        Args:
            query: Original query
            user_profile: Optional user profile for personalization
        
        Returns:
            List of expanded queries
        """
        expanded = [query]  # Always include original
        
        # Nutrition-specific expansions
        nutrition_terms = {
    "protein": ["protein sources", "high protein foods", "protein benefits", "protein requirements"],
    "vitamin": ["vitamin sources", "vitamin benefits", "vitamin deficiency", "vitamin rich foods"],
    "mineral": ["mineral sources", "calcium", "iron benefits", "magnesium", "trace minerals"], 
    "carb": ["carbohydrate sources", "low carb", "carb requirements", "healthy carbs"],
    "fat": ["healthy fats", "fat sources", "omega-3", "good fats bad fats"],
    "water": ["hydration benefits", "daily water intake", "water and metabolism", "electrolytes"], 
    "diet": ["dietary guidelines", "diet plans", "healthy diet", "balanced diet"],
    "weight": ["weight loss", "weight management", "healthy weight", "weight control"],
    "calories": ["calorie content", "calorie counting", "daily calories", "calorie needs"]
}
        
        query_lower = query.lower()
        
        # Add relevant expansions
        for key, expansions in nutrition_terms.items():
            if key in query_lower:
                expanded.extend(expansions[:2])  # Add top 2 expansions
                break
        
        # Personalize based on user profile
        if user_profile:
            dietary_goal = user_profile.get('dietary_goal')
            if dietary_goal:
                expanded.append(f"{query} for {dietary_goal}")
            
            restrictions = user_profile.get('dietary_restrictions', [])
            if restrictions:
                expanded.append(f"{query} {' '.join(restrictions[:2])}")
        
        logger.debug(f"Generated {len(expanded)} expanded queries")
        return expanded[:5]  # Limit to 5 queries
    
    def _rerank_documents(self, query: str, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rerank documents using semantic similarity or other criteria.
        
        Args:
            query: Original query
            docs: Retrieved documents
        
        Returns:
            Reranked documents
        """
        logger.info("Reranking documents")
        
        # Simple reranking: prioritize documents with query terms
        query_terms = set(query.lower().split())
        
        for doc in docs:
            content_lower = doc['content'].lower()
            term_matches = sum(1 for term in query_terms if term in content_lower)
            
            # Combine distance score with term matching
            doc['rerank_score'] = doc['distance'] - (term_matches * 0.05)  # Boost for term matches
        
        # Sort by rerank score
        docs.sort(key=lambda x: x.get('rerank_score', x['distance']))
        
        return docs
    
    def get_stats(self) -> Dict[str, Any]:
        """Get retrieval statistics"""
        return {
            **self.retrieval_stats,
            'cache_hit_rate': (
                self.retrieval_stats['cache_hits'] / self.retrieval_stats['total_queries']
                if self.retrieval_stats['total_queries'] > 0 else 0
            )
        }


# ============================================================================
# CONVERSATION MEMORY MANAGER
# ============================================================================

class ConversationMemoryManager:
    """Manages conversation history with smart context selection"""
    
    def __init__(self, max_turns: int = 5, max_tokens: int = 2000):
        self.max_turns = max_turns
        self.max_tokens = max_tokens
        self.history: List[ConversationTurn] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def add_turn(self, question: str, answer: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a conversation turn"""
        turn = ConversationTurn(
            question=question,
            answer=answer,
            metadata=metadata or {}
        )
        self.history.append(turn)
        
        # Keep only recent turns
        if len(self.history) > self.max_turns:
            self.history = self.history[-self.max_turns:]
        
        logger.debug(f"Added conversation turn. History size: {len(self.history)}")
    
    def load_user_history(self, user_id: str):
        """Load persistent history for a user"""
        history_dir = Path("./data/history")
        history_dir.mkdir(parents=True, exist_ok=True)
        file_path = history_dir / f"{user_id}.json"
        
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Convert dicts back to ConversationTurn objects
                    # We might load MORE than max_turns for analysis, but for RAM we take last N
                    all_turns = [
                        ConversationTurn(
                            question=t['question'], 
                            answer=t['answer'], 
                            metadata=t.get('metadata', {})
                        ) for t in data
                    ]
                    # Keep valid conversation list in memory
                    self.history = all_turns[-self.max_turns:]
                    logger.info(f"Loaded {len(data)} past turns for user {user_id}")
            except Exception as e:
                logger.error(f"Error loading history for {user_id}: {e}")

    def save_turn_for_user(self, user_id: str, turn: ConversationTurn):
        """Append a single turn to persistent user file"""
        if not user_id:
            return

        history_dir = Path("./data/history")
        history_dir.mkdir(parents=True, exist_ok=True)
        file_path = history_dir / f"{user_id}.json"
        
        # Load existing (or init empty)
        history_data = []
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            except Exception:
                history_data = [] # partial/corrupt file
        
        # Append new
        history_data.append(turn.to_dict())
        
        # Save back
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, indent=2, ensure_ascii=False)
    
    def get_context(self, current_query: Optional[str] = None) -> str:
        """
        Get formatted conversation context for prompt.
        
        Args:
            current_query: Optional current query for relevance filtering
        
        Returns:
            Formatted conversation history
        """
        if not self.history:
            return ""
        
        # Select relevant history (most recent or relevant to current query)
        relevant_history = self._select_relevant_history(current_query)
        
        if not relevant_history:
            return ""
        
        formatted = "\n=== CONVERSATION HISTORY ===\n"
        for i, turn in enumerate(relevant_history, 1):
            formatted += f"\nPrevious Question {i}: {turn.question}\n"
            formatted += f"Previous Answer {i}: {turn.answer[:300]}...\n"  # Truncate long answers
        formatted += "\n=== END CONVERSATION HISTORY ===\n"
        
        return formatted
    
    def _select_relevant_history(self, current_query: Optional[str]) -> List[ConversationTurn]:
        """Select most relevant history turns"""
        if not current_query:
            return self.history[-self.max_turns:]
        
        # Simple relevance: check for overlapping keywords
        query_terms = set(current_query.lower().split())
        
        scored_turns = []
        for turn in self.history:
            question_terms = set(turn.question.lower().split())
            relevance_score = len(query_terms & question_terms)
            scored_turns.append((relevance_score, turn))
        
        # Sort by relevance and recency (tie-breaker)
        scored_turns.sort(key=lambda x: (-x[0], -self.history.index(x[1])))
        
        # Return top relevant turns
        return [turn for _, turn in scored_turns[:self.max_turns]]
    
    def clear(self):
        """Clear conversation history"""
        self.history = []
        logger.info("Conversation history cleared")
    
    def save_to_file(self, filepath: Optional[Path] = None):
        """Save conversation history to file"""
        if filepath is None:
            filepath = OUTPUTS_DIR / f"conversation_{self.session_id}.json"
        
        data = [turn.to_dict() for turn in self.history]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved conversation history to: {filepath}")
    
    def get_summary(self) -> str:
        """Get conversation summary"""
        if not self.history:
            return "No conversation history"
        
        summary = f"Conversation Summary ({len(self.history)} turns):\n"
        for i, turn in enumerate(self.history, 1):
            summary += f"{i}. Q: {turn.question[:60]}...\n"
            summary += f"   A: {turn.answer[:80]}...\n"
        
        return summary


# ============================================================================
# MAIN RAG ENGINE
# ============================================================================

class NutritionRAGEngine:
    """
    Complete RAG engine for Nutridine nutrition queries.
    Combines retrieval, conversation memory, and LLM generation.
    """
    
    def __init__(self,
                 vector_db: NutritionVectorDB,
                 llm_provider: str = "gemini",
                 retrieval_config: Optional[RetrievalConfig] = None,
                 enable_memory: bool = True,
                 enable_caching: bool = True):
        """
        Initialize RAG engine.
        
        Args:
            vector_db: Vector database instance
            llm_provider: LLM provider ("gemini" or "groq")
            retrieval_config: Retrieval configuration
            enable_memory: Enable conversation memory
            enable_caching: Enable response caching
        """
        self.vector_db = vector_db
        self.llm_provider = llm_provider
        self.retrieval_config = retrieval_config or RetrievalConfig()
        self.enable_memory = enable_memory
        self.enable_caching = enable_caching
        
        # Initialize components
        self.retriever = NutritionDocumentRetriever(vector_db, self.retrieval_config)
        self.memory = ConversationMemoryManager() if enable_memory else None
        self.prompt_builder = NutridinePromptBuilder(config_path=str(PROMPT_CONFIG_PATH))
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        
        # Load prompt config
        try:
            self.prompt_configs = load_yaml_config(PROMPT_CONFIG_PATH)
        except Exception as e:
            logger.warning(f"Could not load prompt config: {e}")
            self.prompt_configs = {}

        # Load app config
        try:
            self.app_config = load_yaml_config(APP_CONFIG_PATH)
        except Exception as e:
            logger.warning(f"Could not load app config: {e}")
            self.app_config = {}
        
        # Initialize LLM (now using app_config if available)
        self.llm = self._initialize_llm()
        
        logger.info(f"NutritionRAGEngine initialized with {llm_provider} LLM")
    
    def _initialize_llm(self):
        """Initialize LLM based on provider"""
        if self.llm_provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment")
            
            # Get model from config or default
            llm_config = self.app_config.get('llm', {}) if hasattr(self, 'app_config') else {}
            if isinstance(llm_config, dict):
                model_name = llm_config.get('model', "gemini-1.5-flash")
            else:
                model_name = "gemini-1.5-flash"
            # Handle "gemini-3 flash" or other variations if mapped, otherwise pass through
            # Note: LangChain might expect specific model names. 
            # If "gemini-3 flash" is not valid, we might need mapping.
            # For now, assuming user string is valid or alias.
            
            return ChatGoogleGenerativeAI(model=model_name, temperature=0.7)
        
        elif self.llm_provider == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY not found in environment")
            return ChatGroq(model="llama-3.3-70b-versatile", temperature=0.5)
        
        else:
            raise ValueError(f"Unknown LLM provider: {self.llm_provider}")
            
    def _is_greeting(self, question: str) -> bool:
        """Check if the query is a simple greeting or casual chat"""
        greetings = {'hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'thanks', 'thank you', 'how are you'}
        # Clean and tokenize
        cleaned = question.lower().strip("""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~""")
        return cleaned in greetings or (len(cleaned.split()) < 3 and any(g in cleaned for g in greetings))

    def _handle_greeting(self, question: str, user_profile: Optional[Dict[str, Any]]) -> RAGResponse:
        """Handle greetings with a warm, concise response sans RAG"""
        name = user_profile.get('name', 'there') if user_profile else 'there'
        
        # Determine if this is the first interaction (empty memory)
        is_first_chat = not self.memory or len(self.memory.history) == 0
        
        if is_first_chat:
            answer = f"Hello {name}! It's nice to meet you. I'm ready to help you achieve your nutrition and health goals."
        else:
            # Get time of day
            hour = datetime.now().hour
            if hour < 12:
                time_greeting = "Good morning"
            elif 12 <= hour < 17:
                time_greeting = "Good afternoon"
            else:
                time_greeting = "Good evening"
                
            answer = f"{time_greeting} {name}, how may I help you?"
            
        return RAGResponse(
            query=question,
            answer=answer,
            retrieved_docs=[],
            retrieval_method="greeting_fast_path",
            conversation_context_used=False,
            metadata={'workflow': 'greeting_bypass', 'type': 'first_time' if is_first_chat else 'returning'}
        )

    
    def query(self, 
             question: str, 
             user_profile: Optional[Dict[str, Any]] = None,
             use_memory: Optional[bool] = None,
             cuisine_type: str = "both") -> RAGResponse:
        """
        Process a user question using LLM with RAG context.
        
        WORKFLOW (from prompt_config.yaml):
        1. Safety Check - Check allergens first
        2. Load Context - User profile and conversation history
        3. Database Query - Vector search for Nigerian food context
        4. Apply Reasoning - Use prompt_config reasoning strategy
        5. Generate Response - LLM generates final response
        
        Args:
            question: User's question
            user_profile: Optional user profile for personalization
            use_memory: Whether to use conversation memory
            cuisine_type: 'local', 'continental', or 'both'
        """
        start_time = datetime.now()
        use_memory = use_memory if use_memory is not None else self.enable_memory
        
        logger.info(f"Processing query: {question} (Cuisine: {cuisine_type})")
        
        # Fast Path: Check for greeting/casual chat
        if self._is_greeting(question):
            logger.info("Detected greeting - using fast path")
            return self._handle_greeting(question, user_profile)
        
        # Check cache
        if self.enable_caching:
            cache_key = get_cache_key(f"rag_{question}_{user_profile}_{cuisine_type}")
            cached = load_from_cache(cache_key, max_age_seconds=1800)  # 30 min cache
            if cached:
                logger.info("Returning cached response")
                return RAGResponse(**cached)
        
        # STEP 1: Safety Check - Extract allergens for context
        allergen_context = self._build_allergen_safety_context(user_profile)

        
        # STEP 2: Load Context - User profile
        profile_context = self._build_profile_context(user_profile)
        
        # STEP 3: Database Query - Retrieve Nigerian food context from vector DB
        retrieved_docs = self.retriever.retrieve_documents(question, user_profile)
        docs_context = self._build_docs_context(retrieved_docs)
        
        # Add conversation context
        conversation_context = ""
        if use_memory and self.memory:
            conversation_context = self.memory.get_context(question)
        
        # STEP 4 & 5: Apply Reasoning + Generate Response - LLM is PRIMARY
        prompt = self._build_llm_first_prompt(
            question=question,
            allergen_context=allergen_context,
            profile_context=profile_context,
            docs_context=docs_context,
            conversation_context=conversation_context,
            cuisine_type=cuisine_type
        )
        
        # Get LLM response (PRIMARY)
        try:
            response = self.llm.invoke(prompt)
            answer = response.content
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return self._generate_error_response(question, str(e))
        
        # Create response object
        rag_response = RAGResponse(
            query=question,
            answer=answer,
            retrieved_docs=[{
                'content': doc['content'][:200],
                'metadata': doc['metadata']
            } for doc in retrieved_docs[:5]] if retrieved_docs else [],
            retrieval_method="llm_first_with_rag_context",
            conversation_context_used=use_memory and self.memory and len(self.memory.history) > 0,
            metadata={
                'num_docs_retrieved': len(retrieved_docs) if retrieved_docs else 0,
                'user_profile_used': user_profile is not None,
                'workflow': 'prompt_config_5step'
            }
        )
        
        # Add to memory
        if use_memory and self.memory:
            turn = ConversationTurn(
                question=question,
                answer=answer,
                metadata={'rag_metadata': rag_response.metadata}
            )
            self.memory.add_turn(question, answer, {'rag_metadata': rag_response.metadata})
            
            # Persistent Save if user logged in
            if user_profile and 'user_id' in user_profile:
                 self.memory.save_turn_for_user(user_profile['user_id'], turn)
        
        # Cache response
        if self.enable_caching:
            save_to_cache(rag_response.to_dict(), cache_key)
        
        logger.info(f"Generated response ({len(answer)} chars)")
        return rag_response

    def _build_allergen_safety_context(self, user_profile: Optional[Dict[str, Any]]) -> str:
        """STEP 1: Build allergen safety context from user profile"""
        if not user_profile:
            return ""
        
        allergies = user_profile.get('allergies', [])
        if not allergies:
            return ""
        
        context = "\n === CRITICAL ALLERGEN SAFETY CHECK ===\n"
        context += "You MUST check ALL recommendations against these allergens:\n\n"
        
        for allergy in allergies:
            if isinstance(allergy, dict):
                allergen = allergy.get('allergen', 'Unknown')
                severity = allergy.get('severity', 'unknown')
                hidden_sources = allergy.get('hidden_sources', [])
                safe_alternatives = allergy.get('safe_alternatives', [])
                
                context += f"**{allergen}** (Severity: {severity.upper()})\n"
                if hidden_sources:
                    context += f"  - Hidden sources: {', '.join(hidden_sources[:5])}\n"
                if safe_alternatives:
                    context += f"  - Safe alternatives: {', '.join(safe_alternatives)}\n"
            else:
                context += f"- {allergy}\n"
        
        context += "\nIF ANY INGREDIENT CONTAINS THESE ALLERGENS → STOP → WARN USER → PROVIDE ALTERNATIVES\n"
        context += "=== END ALLERGEN CHECK ===\n"
        
        return context
    
    def _build_profile_context(self, user_profile: Optional[Dict[str, Any]]) -> str:
        """STEP 2: Build user profile context"""
        if not user_profile:
            return ""
        
        context = "\n=== USER PROFILE ===\n"
        context += f"Name: {user_profile.get('name', 'User')}\n"
        context += f"Location: {user_profile.get('location', 'Nigeria')}\n"
        
        # Regional cuisines
        regional_cuisines = user_profile.get('regional_cuisines', [])
        if regional_cuisines:
            context += f"Preferred Cuisines: {', '.join(regional_cuisines)}\n"
        
        # Health info
        context += f"BMI Category: {user_profile.get('bmi_category', 'Not specified')}\n"
        context += f"Activity Level: {user_profile.get('activity_level', 'moderate')}\n"
        
        # Goals
        health_goals = user_profile.get('health_goals', [])
        if health_goals:
            context += f"Health Goals: {', '.join(health_goals)}\n"
        
        # Dietary preferences
        dietary_prefs = user_profile.get('dietary_preferences', [])
        if dietary_prefs:
            context += f"Dietary Preferences: {', '.join(dietary_prefs)}\n"
        
        # Nutritional targets
        target_calories = user_profile.get('target_calories')
        if target_calories:
            context += f"Target Calories: {target_calories} kcal/day\n"
        
        target_macros = user_profile.get('target_macros', {})
        if target_macros:
            context += f"Target Protein: {target_macros.get('protein_g', 'N/A')}g | "
            context += f"Carbs: {target_macros.get('carbs_g', 'N/A')}g | "
            context += f"Fat: {target_macros.get('fat_g', 'N/A')}g\n"
        
        # Medical conditions
        medical_conditions = user_profile.get('medical_conditions', [])
        if medical_conditions and medical_conditions != ['None']:
            context += f"Medical Conditions: {', '.join(medical_conditions)}\n"
        
        context += "=== END USER PROFILE ===\n"
        return context
    
    def _build_docs_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """STEP 3: Build context from retrieved Nigerian food database"""
        if not retrieved_docs:
            return "\n[No specific Nigerian food matches found in database - use general nutrition knowledge]\n"
        
        context = "\n=== NIGERIAN FOOD DATABASE CONTEXT ===\n"
        for i, doc in enumerate(retrieved_docs[:8], 1):  # Top 8 matches
            metadata = doc.get('metadata', {})
            context += f"\n[{i}] {metadata.get('title', 'Unknown Dish')}\n"
            context += f"    Category: {metadata.get('food_category', metadata.get('category', 'N/A'))}\n"
            context += f"    Region: {metadata.get('regional_association', 'National')}\n"
            context += f"    Ingredients: {metadata.get('ingredients', 'N/A')}\n"
            if 'content' in doc:
                content_preview = doc['content'][:200].replace('\n', ' ')
                context += f"    Details: {content_preview}...\n"
        
        context += "=== END DATABASE CONTEXT ===\n"
        return context
    
    def _build_llm_first_prompt(self,
                                question: str,
                                allergen_context: str,
                                profile_context: str,
                                docs_context: str,
                                conversation_context: str,
                                cuisine_type: str) -> str:
        """STEPS 4 & 5: Build LLM-first prompt following prompt_config.yaml"""
        
        # Get role from prompt_config
        rag_config = self.prompt_configs.get('rag_nutrition_advisor', {})
        role = rag_config.get('role', 'You are the Nutridine AI Nutrition Advisor.')
        
        # Get style requirements
        style = rag_config.get('style_requirements', {})
        forbidden_intros = style.get('forbidden_intros', [])
        
        # Cuisine instruction
        cuisine_instr = ""
        if cuisine_type == "local":
            cuisine_instr = "Focus EXCLUSIVELY on Nigerian/African cuisines and local ingredients."
        elif cuisine_type == "continental":
            cuisine_instr = "Focus EXCLUSIVELY on Continental/International cuisines."
        else:
            cuisine_instr = "Provide a balanced mix of Nigerian local dishes and Continental options."
        
        prompt = f"""{role}

CRITICAL WORKFLOW - Follow this 5-step process:

1. **SAFETY CHECK FIRST** - ALWAYS check for allergens before ANY recommendation
{allergen_context}

2. **USER CONTEXT** - Personalize ALL responses to this user's profile:
{profile_context}

3. **DATABASE REFERENCE** - Use this Nigerian food knowledge:
{docs_context}

{conversation_context}

STYLE REQUIREMENTS:
- **FOCUS ON DISHES/MEALS**: The user wants to know WHAT TO EAT, not just raw ingredients. Recommend complete dishes (e.g., "Pounded Yam with Egusi Soup") rather than just "Yam".
- Start DIRECTLY with the answer - NO filler intros
- NEVER start with: "As a nutrition advisor...", "I'd be happy to help..."
- START DIRECTLY with the recommendation or answer
- Reference user's specific goals in first sentence
- Include Nigerian serving sizes and preparation tips
- DO NOT include cost estimates or prices (e.g. ₦200)
- Show macro alignment: "32g protein (X% of your daily target)"

SPECIAL INSTRUCTION FOR GREETINGS/CASUAL CHAT:
- If the user says "Hello", "Hi", "Thanks", or engages in casual chat:
  - Respond warmly and professionally using the user's name if known.
  - Briefly reiterate that you are ready to help with their specific health goals (mention them).
  - DO NOT generate a full meal plan or nutrition lecture for a simple greeting.
  - Keep it under 2 sentences.

CUISINE PREFERENCE: {cuisine_instr}

USER'S QUESTION: {question}

Provide a comprehensive, personalized response following the Nutridine prompt guidelines.
If the user has allergies, ALWAYS check recommendations against their allergen list first.
"""
        
        return prompt

    
    def _build_rag_prompt(self,
                         question: str,
                         retrieved_docs: List[Dict[str, Any]],
                         user_profile: Optional[Dict[str, Any]],
                         use_memory: bool,
                         cuisine_type: str = "both") -> str:
        """Build complete RAG prompt"""
        
        # Get base prompt from config
        prompt_config = self.prompt_configs.get('rag_nutrition_advisor_enhanced', {})

        # Define Cuisine Instruction
        cuisine_instr = ""
        if cuisine_type == "local":
            cuisine_instr = "IMPORTANT: Focus EXCLUSIVELY on Nigerian/African cuisines and local ingredients."
        elif cuisine_type == "continental":
            cuisine_instr = "IMPORTANT: Focus EXCLUSIVELY on Continental/International cuisines."
        else:
            cuisine_instr = "Provide a balanced mix of Nigerian local dishes and Continental options."
        
        # Format retrieved documents
        docs_context = "\n\n=== RELEVANT NUTRITION INFORMATION ===\n"
        for i, doc in enumerate(retrieved_docs, 1):
            docs_context += f"\n[Document {i}]\n"
            docs_context += f"Source: {doc['metadata'].get('source', 'Unknown')}\n"
            docs_context += f"Category: {doc['metadata'].get('category', 'General')}\n"
            docs_context += f"Content: {doc['content']}\n"
            docs_context += "-" * 60 + "\n"
        docs_context += "=== END NUTRITION INFORMATION ===\n\n"
        
        # Add conversation context
        conversation_context = ""
        if use_memory and self.memory:
            conversation_context = self.memory.get_context(question)
        
        # Add user profile
        profile_context = ""
        if user_profile:
            profile_context = "\n=== USER PROFILE ===\n"
            profile_context += f"Name: {user_profile.get('name', 'User')}\n"
            profile_context += f"Location: {user_profile.get('location', 'Unknown')}\n"
            profile_context += f"Dietary Goal: {user_profile.get('dietary_goal', 'Not specified')}\n"
            
            # Handle list or string for restrictions
            restrictions = user_profile.get('dietary_restrictions', [])
            if isinstance(restrictions, list):
                restrictions_str = ', '.join(restrictions)
            else:
                restrictions_str = str(restrictions)
            profile_context += f"Restrictions: {restrictions_str or 'None'}\n"
            
            # Handle list or string for allergies
            allergies = user_profile.get('allergies', [])
            if isinstance(allergies, list):
                allergies_str = ', '.join(allergies)
            else:
                allergies_str = str(allergies)
            profile_context += f"Allergies: {allergies_str or 'None'}\n"
            
            profile_context += "=== END USER PROFILE ===\n\n"
        
        # Build final prompt
        role = prompt_config.get('role', 'You are a nutrition advisor.')
        instructions = prompt_config.get('instruction', 'Answer the question based on the provided documents.')
        
        prompt = f"""{role}



{instructions}
{cuisine_instr}

{self._get_reasoning_strategy()}

{profile_context}{docs_context}{conversation_context}

USER'S QUESTION: {question}

Provide a comprehensive, evidence-based answer using the information from the retrieved documents. 
If user profile or conversation history is provided, personalize your response accordingly.
Remember to follow the cuisine preference: {cuisine_type}.
"""
        
        return prompt
    
    def _get_reasoning_strategy(self) -> str:
        """Get reasoning strategy from config"""
        if not hasattr(self, 'app_config') or not self.app_config:
            return ""
        
        strategies = self.app_config.get('reasoning_strategies', {})
        
        # Prioritize ConceptClarification for better context awareness
        strategy = strategies.get('ConceptClarification')
        if not strategy:
            # Fallback to CoT
            strategy = strategies.get('CoT', "")
        
        if strategy:
            return f"\n=== REASONING STRATEGY ===\n{strategy}\n"
        return ""
    
    def _generate_fallback_response(self, question: str, user_profile: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Generate fallback response using AI when no documents found"""
        logger.info("No documents found in RAG - using AI fallback")
        
        # Build profile context for fallback
        profile_context = ""
        if user_profile:
            profile_context = f"""
USER PROFILE CONTEXT:
Name: {user_profile.get('name', 'User')}
Goals: {user_profile.get('dietary_goal', 'Not specified')}
Restrictions: {', '.join(user_profile.get('dietary_restrictions', [])) if isinstance(user_profile.get('dietary_restrictions'), list) else user_profile.get('dietary_restrictions')}
Allergies: {', '.join(user_profile.get('allergies', [])) if isinstance(user_profile.get('allergies'), list) else user_profile.get('allergies')}
"""

        # Use LLM to answer based on general nutrition knowledge
        fallback_prompt = f"""You are a knowledgeable nutrition advisor. The user asked a nutrition-related question,
but we don't have specific documentation about it in our database.

User's Question: {question}

{profile_context}

Provide a helpful, evidence-based answer based on general nutrition science knowledge.

CRITICAL INSTRUCTIONS:
1. If the user has DIETARY RESTRICTIONS (e.g., Vegetarian, Halal, Allergies), you MUST strictly adhere to them. 
   - DO NOT suggest meat to a vegetarian.
   - DO NOT suggest allergens to someone with allergies.
2. Personalize the advice based on their health goals.
3. If it's not related to nutrition/food/health, politely redirect the user.
4. Do NOT use filler intros like "As a nutrition advisor...". Start directly with the answer.

Guidelines:
- Be helpful and informative
- Base answers on established nutrition science
- Mention consulting a healthcare provider for medical conditions
- Keep answers concise but complete
- Flag if you need more context to answer properly"""
        
        try:
            response = self.llm.invoke(fallback_prompt)
            answer = response.content
            logger.info("AI fallback response generated successfully")
        except Exception as e:
            logger.error(f"Error generating AI fallback: {e}")
            answer = (
                f"I don't have specific information about '{question}' in my nutrition database, "
                "and I'm having trouble generating a response. "
                "For personalized nutrition advice, please consult a registered dietitian or nutritionist."
            )
        
        return RAGResponse(
            query=question,
            answer=answer,
            retrieved_docs=[],
            retrieval_method="ai_fallback",
            conversation_context_used=False,
            metadata={'fallback': True, 'used_ai': True}
        )
    
    def _generate_error_response(self, question: str, error: str) -> RAGResponse:
        """Generate error response"""
        answer = (
            "I encountered an error processing your question. "
            "Please try rephrasing or ask a different nutrition-related question."
        )
        
        return RAGResponse(
            query=question,
            answer=answer,
            retrieved_docs=[],
            retrieval_method="error",
            conversation_context_used=False,
            metadata={'error': error}
        )
    
    def update_config(self, **kwargs):
        """Update retrieval configuration"""
        for key, value in kwargs.items():
            if hasattr(self.retrieval_config, key):
                setattr(self.retrieval_config, key, value)
                logger.info(f"Updated config: {key}={value}")
    
    def clear_memory(self):
        """Clear conversation memory"""
        if self.memory:
            self.memory.clear()
    
    def save_conversation(self, filepath: Optional[Path] = None):
        """Save conversation history"""
        if self.memory:
            self.memory.save_to_file(filepath)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics"""
        return {
            'retrieval_stats': self.retriever.get_stats(),
            'memory_turns': len(self.memory.history) if self.memory else 0,
            'llm_provider': self.llm_provider
        }


# ============================================================================
# INTERACTIVE CLI
# ============================================================================

def run_interactive_cli():
    """Run interactive CLI for Nutridine RAG Assistant"""
    
    # Setup logging
    setup_logging(log_level="INFO", log_file=LOG_FILE)
    
    # Initialize vector database
    vector_db = NutritionVectorDB()
    vector_db.initialize_db(delete_existing=False)
    
    # Initialize RAG engine
    llm_provider = os.getenv("LLM_PROVIDER", "gemini")  # or "groq"
    rag_engine = NutritionRAGEngine(
        vector_db=vector_db,
        llm_provider=llm_provider,
        enable_memory=True,
        enable_caching=True
    )
    
    # Initialize User Loader
    user_loader = UserProfileLoader()
    current_user_profile = None
    
    print("\n" + "=" * 80)
    print(" NUTRIDINE AI HEALTH ADVISOR - RAG ASSISTANT")
    print("=" * 80)
    print("\nFeatures:")
    print("  ✓ Intelligent query expansion for comprehensive answers")
    print("  ✓ Conversation memory for contextual responses")
    print("  ✓ Real-time nutrition data from USDA and trusted sources")
    print("  ✓ Personalized recommendations based on user profile")
    print("\nCommands:")
    print("  - Type your nutrition question to get an answer")
    print("  - 'login <ID>' - Login as user (e.g., login ND-001)")
    print("  - 'whoami' - detailed user info")
    print("  - 'config' - Change retrieval parameters")
    print("  - 'memory on/off' - Toggle conversation memory")
    print("  - 'expansion on/off' - Toggle query expansion")
    print("  - 'history' - View conversation history")
    print("  - 'stats' - View retrieval statistics")
    print("  - 'clear' - Clear conversation history")
    print("  - 'save' - Save conversation to file")
    print("  - 'exit' - Quit the application")
    print("=" * 80 + "\n")
    
    # Auto-login if arg provided? No, straightforward interaction.
    
    while True:
        try:
            # Dynamic prompt based on user
            user_prompt = f" ({current_user_profile['name']})" if current_user_profile else ""
            query = input(f"\n🍎 Ask a nutrition question{user_prompt}: ").strip()
            
            if not query:
                continue
            
            if query.lower() == "exit":
                print("\n👋 Goodbye! Stay healthy!\n")
                break
            
            elif query.lower().startswith("login "):
                user_id = query.split(" ")[1].strip()
                profile = user_loader.get_rag_profile(user_id)
                if profile:
                    current_user_profile = profile
                    print(f"\n✅ Logged in as: {profile['name']}")
                    print(f"   Goals: {profile['dietary_goal']}")
                    print(f"   Allergies: {', '.join(profile['allergies'])}")
                    rag_engine.clear_memory() # Clear memory on user switch
                    print("   (Conversation memory cleared for new user)")
                else:
                    print(f"\n❌ User ID '{user_id}' not found.")
                continue
            
            elif query.lower() == "whoami":
                if current_user_profile:
                    print("\n👤 Current User Profile:")
                    print(json.dumps(current_user_profile, indent=2))
                else:
                    print("\n👤 Not logged in. Use 'login ND-xxx'")
                continue
            
            elif query.lower() == "config":
                print("\n⚙️  Configuration Settings:")
                n_results = int(input(f"  Top K documents (current: {rag_engine.retrieval_config.n_results}): ") or rag_engine.retrieval_config.n_results)
                threshold = float(input(f"  Similarity threshold (current: {rag_engine.retrieval_config.threshold}): ") or rag_engine.retrieval_config.threshold)
                
                rag_engine.update_config(n_results=n_results, threshold=threshold)
                print("✓ Configuration updated!\n")
                continue
            
            elif query.lower() == "memory on":
                rag_engine.enable_memory = True
                print("✓ Conversation memory ON\n")
                continue
            
            elif query.lower() == "memory off":
                rag_engine.enable_memory = False
                print("✓ Conversation memory OFF\n")
                continue
            
            elif query.lower() == "expansion on":
                rag_engine.update_config(use_query_expansion=True)
                print("✓ Query expansion ON\n")
                continue
            
            elif query.lower() == "expansion off":
                rag_engine.update_config(use_query_expansion=False)
                print("✓ Query expansion OFF\n")
                continue
            
            elif query.lower() == "history":
                if rag_engine.memory:
                    print("\n" + rag_engine.memory.get_summary())
                else:
                    print("\n📭 No conversation history (memory disabled)\n")
                continue
            
            elif query.lower() == "stats":
                stats = rag_engine.get_stats()
                print("\n📊 Engine Statistics:")
                print(f"  Total queries: {stats['retrieval_stats']['total_queries']}")
                print(f"  Cache hit rate: {stats['retrieval_stats']['cache_hit_rate']:.2%}")
                print(f"  Avg docs retrieved: {stats['retrieval_stats']['avg_docs_retrieved']:.1f}")
                print(f"  Memory turns: {stats['memory_turns']}")
                print(f"  LLM provider: {stats['llm_provider']}\n")
                continue
            
            elif query.lower() == "clear":
                rag_engine.clear_memory()
                print("✓ Conversation history cleared!\n")
                continue
            
            elif query.lower() == "save":
                rag_engine.save_conversation()
                print("✓ Conversation saved!\n")
                continue
            
            # Process nutrition query
            else:
                # Process query through RAG engine with user profile
                response = rag_engine.query(
                    question=query, 
                    user_profile=current_user_profile
                )
 
            print("🧠 Nutridine AI Health Advisor Response:\n")
            print(response)
            print("\n" + "=" * 80 + "\n")
        except Exception as e:
            logger.error(f"Error in interactive CLI: {e}")
            print(f"❗ An error occurred: {e}\n")
