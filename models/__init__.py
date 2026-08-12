"""
Models package for the restaurant recommendation system
"""

from .collaborative_filtering import CollaborativeFilteringRecommender
from .content_based import ContentBasedRecommender
from .hybrid_recommender import HybridRecommender

# HealthAdvisor is intentionally NOT imported here: it pulls in the heavy AI/LLM
# stack (chromadb, langchain, google-generativeai). It is re-exported via
# models.ai_health_advisor and imported lazily by api.py / app.py only when the
# advisor is actually used.

__all__ = [
    'CollaborativeFilteringRecommender',
    'ContentBasedRecommender',
    'HybridRecommender',
]
