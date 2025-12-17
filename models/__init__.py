"""
Models package for the restaurant recommendation system
"""

from .collaborative_filtering import CollaborativeFilteringRecommender
from .content_based import ContentBasedRecommender
from .hybrid_recommender import HybridRecommender
from .ai_health_advisor import HealthAdvisor

__all__ = [
    'CollaborativeFilteringRecommender',
    'ContentBasedRecommender',
    'HybridRecommender',
    'HealthAdvisor'
]
