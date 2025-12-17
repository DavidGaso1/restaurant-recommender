"""
Hybrid Recommendation System
Combines collaborative filtering and content-based approaches
"""

import numpy as np
from models.collaborative_filtering import CollaborativeFilteringRecommender
from models.content_based import ContentBasedRecommender


class HybridRecommender:
    def __init__(self, collab_weight=0.5, content_weight=0.5, method='user-based'):
        """
        Initialize the hybrid recommender
        
        Args:
            collab_weight: Weight for collaborative filtering (0-1)
            content_weight: Weight for content-based filtering (0-1)
            method: Collaborative filtering method ('user-based' or 'item-based')
        """
        self.collab_weight = collab_weight
        self.content_weight = content_weight
        self.collaborative_recommender = CollaborativeFilteringRecommender(method=method)
        self.content_recommender = ContentBasedRecommender()
        self.users = []
        self.items = []
        self.interactions = []
        
    def fit(self, users, items, interactions):
        """
        Fit both recommendation models
        
        Args:
            users: List of user dictionaries
            items: List of item dictionaries
            interactions: List of interaction dictionaries
        """
        self.users = users
        self.items = items
        self.interactions = interactions
        
        # Fit collaborative filtering model
        self.collaborative_recommender.fit(interactions)
        
        # Fit content-based model
        self.content_recommender.fit(items, users, interactions)
    
    def predict_rating(self, user_id, item_id):
        """
        Predict rating using hybrid approach
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            
        Returns:
            Predicted rating
        """
        # Get predictions from both models
        collab_rating = self.collaborative_recommender.predict_rating(user_id, item_id)
        content_rating = self.content_recommender.predict_rating(user_id, item_id)
        
        # Weighted combination
        hybrid_rating = (
            self.collab_weight * collab_rating +
            self.content_weight * content_rating
        )
        
        return hybrid_rating
    
    def recommend(self, user_id, top_n=10, filter_dietary=True, exclude_rated=True,
                  diversity_boost=False, boost_factor=0.2):
        """
        Generate hybrid recommendations for a user
        
        Args:
            user_id: User identifier
            top_n: Number of recommendations to return
            filter_dietary: Whether to filter by dietary restrictions
            exclude_rated: Whether to exclude already rated items
            diversity_boost: Whether to boost diverse recommendations
            boost_factor: Factor for diversity boosting (0-1)
            
        Returns:
            List of dictionaries with item details and scores
        """
        # Get all item IDs
        all_item_ids = set(item['item_id'] for item in self.items)
        
        # Filter out already rated items if requested
        if exclude_rated:
            rated_items = set(
                i['item_id'] for i in self.interactions
                if i['user_id'] == user_id
            )
            candidate_items = all_item_ids - rated_items
        else:
            candidate_items = all_item_ids
        
        # Calculate hybrid scores for all candidates
        predictions = []
        for item_id in candidate_items:
            # Check dietary compatibility
            if filter_dietary and not self.content_recommender.check_dietary_compatibility(
                user_id, item_id, self.users
            ):
                continue
            
            # Get hybrid prediction
            score = self.predict_rating(user_id, item_id)
            
            # Apply diversity boost if requested
            if diversity_boost:
                score = self._apply_diversity_boost(
                    user_id, item_id, score, predictions, boost_factor
                )
            
            # Get item details
            item = next((i for i in self.items if i['item_id'] == item_id), None)
            if item:
                predictions.append({
                    'item_id': item_id,
                    'name': item.get('name', 'Unknown'),
                    'restaurant': item.get('restaurant', 'Unknown'),
                    'cuisine': item.get('cuisine', 'Unknown'),
                    'score': score,
                    'dietary_tags': item.get('dietary_tags', []),
                    'calories': item.get('nutrition', {}).get('calories', 0)
                })
        
        # Sort by score
        predictions.sort(key=lambda x: x['score'], reverse=True)
        
        return predictions[:top_n]
    
    def _apply_diversity_boost(self, user_id, item_id, base_score, current_predictions, boost_factor):
        """
        Apply diversity boosting to avoid too similar recommendations
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            base_score: Base prediction score
            current_predictions: List of current predictions
            boost_factor: Boosting factor
            
        Returns:
            Adjusted score
        """
        if not current_predictions:
            return base_score
        
        # Get similar items already in predictions
        similar_items = self.content_recommender.get_similar_items(item_id, top_n=5)
        similar_ids = set(sid for sid, _ in similar_items)
        
        # Count how many similar items are already recommended
        overlap_count = sum(
            1 for pred in current_predictions[:10]
            if pred['item_id'] in similar_ids
        )
        
        # Reduce score if too many similar items
        penalty = overlap_count * boost_factor
        adjusted_score = base_score * (1 - penalty)
        
        return max(0, adjusted_score)
    
    def get_explanation(self, user_id, item_id):
        """
        Generate explanation for why an item is recommended
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            
        Returns:
            Dictionary with explanation components
        """
        explanation = {
            'collaborative_score': self.collaborative_recommender.predict_rating(user_id, item_id),
            'content_score': self.content_recommender.predict_rating(user_id, item_id),
            'hybrid_score': self.predict_rating(user_id, item_id),
            'similar_users': self.collaborative_recommender.get_similar_users(user_id, top_n=3),
            'similar_items': self.content_recommender.get_similar_items(item_id, top_n=3)
        }
        
        return explanation
    
    def recommend_similar_to_item(self, item_id, user_id=None, top_n=10):
        """
        Recommend items similar to a given item
        
        Args:
            item_id: Item identifier
            user_id: Optional user identifier for personalization
            top_n: Number of recommendations
            
        Returns:
            List of similar items with scores
        """
        # Get content-based similar items
        similar_items = self.content_recommender.get_similar_items(item_id, top_n=top_n*2)
        
        recommendations = []
        for similar_id, similarity in similar_items:
            item = next((i for i in self.items if i['item_id'] == similar_id), None)
            if item:
                score = similarity
                
                # Personalize if user_id provided
                if user_id:
                    user_pref_score = self.predict_rating(user_id, similar_id)
                    score = 0.7 * similarity + 0.3 * (user_pref_score / 5.0)
                
                recommendations.append({
                    'item_id': similar_id,
                    'name': item.get('name', 'Unknown'),
                    'restaurant': item.get('restaurant', 'Unknown'),
                    'cuisine': item.get('cuisine', 'Unknown'),
                    'score': score,
                    'similarity': similarity
                })
        
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:top_n]
    
    def get_trending_items(self, time_window_days=7, top_n=10):
        """
        Get trending items based on recent interactions
        
        Args:
            time_window_days: Number of days to consider
            top_n: Number of trending items to return
            
        Returns:
            List of trending items with scores
        """
        from datetime import datetime, timedelta
        from collections import Counter
        
        # Calculate cutoff time
        cutoff = datetime.now() - timedelta(days=time_window_days)
        
        # Count recent interactions
        recent_items = []
        for interaction in self.interactions:
            if 'timestamp' in interaction:
                timestamp = datetime.fromisoformat(interaction['timestamp'].replace('Z', '+00:00'))
                if timestamp >= cutoff:
                    # Weight by rating
                    weight = interaction['rating'] / 5.0
                    recent_items.extend([interaction['item_id']] * int(weight * 10))
        
        # Get most common items
        item_counts = Counter(recent_items)
        trending = []
        
        for item_id, count in item_counts.most_common(top_n):
            item = next((i for i in self.items if i['item_id'] == item_id), None)
            if item:
                trending.append({
                    'item_id': item_id,
                    'name': item.get('name', 'Unknown'),
                    'restaurant': item.get('restaurant', 'Unknown'),
                    'cuisine': item.get('cuisine', 'Unknown'),
                    'trend_score': count,
                    'recent_orders': count
                })
        
        return trending
