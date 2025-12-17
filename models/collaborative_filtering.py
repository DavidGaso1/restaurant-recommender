"""
Collaborative Filtering Recommendation Model
Implements both user-based and item-based collaborative filtering
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import csr_matrix


class CollaborativeFilteringRecommender:
    def __init__(self, method='user-based', min_common_items=2):
        """
        Initialize the collaborative filtering recommender
        
        Args:
            method: 'user-based' or 'item-based'
            min_common_items: Minimum number of common items for similarity calculation
        """
        self.method = method
        self.min_common_items = min_common_items
        self.user_item_matrix = None
        self.similarity_matrix = None
        self.user_id_map = {}
        self.item_id_map = {}
        self.reverse_user_map = {}
        self.reverse_item_map = {}
        
    def fit(self, interactions):
        """
        Fit the collaborative filtering model
        
        Args:
            interactions: List of interaction dictionaries with user_id, item_id, rating
        """
        # Create mappings
        unique_users = sorted(set(i['user_id'] for i in interactions))
        unique_items = sorted(set(i['item_id'] for i in interactions))
        
        self.user_id_map = {uid: idx for idx, uid in enumerate(unique_users)}
        self.item_id_map = {iid: idx for idx, iid in enumerate(unique_items)}
        self.reverse_user_map = {idx: uid for uid, idx in self.user_id_map.items()}
        self.reverse_item_map = {idx: iid for iid, idx in self.item_id_map.items()}
        
        # Create user-item matrix
        n_users = len(unique_users)
        n_items = len(unique_items)
        self.user_item_matrix = np.zeros((n_users, n_items))
        
        for interaction in interactions:
            user_idx = self.user_id_map[interaction['user_id']]
            item_idx = self.item_id_map[interaction['item_id']]
            self.user_item_matrix[user_idx, item_idx] = interaction['rating']
        
        # Calculate similarity matrix
        if self.method == 'user-based':
            self.similarity_matrix = cosine_similarity(self.user_item_matrix)
        else:  # item-based
            self.similarity_matrix = cosine_similarity(self.user_item_matrix.T)
    
    def predict_rating(self, user_id, item_id):
        """
        Predict rating for a user-item pair
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            
        Returns:
            Predicted rating
        """
        if user_id not in self.user_id_map or item_id not in self.item_id_map:
            return 0.0
        
        user_idx = self.user_id_map[user_id]
        item_idx = self.item_id_map[item_id]
        
        if self.method == 'user-based':
            return self._predict_user_based(user_idx, item_idx)
        else:
            return self._predict_item_based(user_idx, item_idx)
    
    def _predict_user_based(self, user_idx, item_idx):
        """Predict using user-based collaborative filtering"""
        similarities = self.similarity_matrix[user_idx]
        item_ratings = self.user_item_matrix[:, item_idx]
        
        # Only consider users who rated this item
        mask = item_ratings > 0
        if not np.any(mask):
            return 0.0
        
        numerator = np.sum(similarities[mask] * item_ratings[mask])
        denominator = np.sum(np.abs(similarities[mask]))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    def _predict_item_based(self, user_idx, item_idx):
        """Predict using item-based collaborative filtering"""
        similarities = self.similarity_matrix[item_idx]
        user_ratings = self.user_item_matrix[user_idx]
        
        # Only consider items the user has rated
        mask = user_ratings > 0
        if not np.any(mask):
            return 0.0
        
        numerator = np.sum(similarities[mask] * user_ratings[mask])
        denominator = np.sum(np.abs(similarities[mask]))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    def recommend(self, user_id, top_n=10, exclude_rated=True):
        """
        Generate recommendations for a user
        
        Args:
            user_id: User identifier
            top_n: Number of recommendations to return
            exclude_rated: Whether to exclude already rated items
            
        Returns:
            List of (item_id, predicted_rating) tuples
        """
        if user_id not in self.user_id_map:
            return []
        
        user_idx = self.user_id_map[user_id]
        predictions = []
        
        for item_idx in range(self.user_item_matrix.shape[1]):
            item_id = self.reverse_item_map[item_idx]
            
            # Skip if user has already rated this item
            if exclude_rated and self.user_item_matrix[user_idx, item_idx] > 0:
                continue
            
            predicted_rating = self.predict_rating(user_id, item_id)
            predictions.append((item_id, predicted_rating))
        
        # Sort by predicted rating
        predictions.sort(key=lambda x: x[1], reverse=True)
        return predictions[:top_n]
    
    def get_similar_users(self, user_id, top_n=5):
        """
        Find similar users
        
        Args:
            user_id: User identifier
            top_n: Number of similar users to return
            
        Returns:
            List of (user_id, similarity_score) tuples
        """
        if user_id not in self.user_id_map:
            return []
        
        user_idx = self.user_id_map[user_id]
        similarities = self.similarity_matrix[user_idx]
        
        # Get top N similar users (excluding the user themselves)
        similar_indices = np.argsort(similarities)[::-1][1:top_n+1]
        
        return [(self.reverse_user_map[idx], similarities[idx]) for idx in similar_indices]
    
    def get_similar_items(self, item_id, top_n=5):
        """
        Find similar items
        
        Args:
            item_id: Item identifier
            top_n: Number of similar items to return
            
        Returns:
            List of (item_id, similarity_score) tuples
        """
        if item_id not in self.item_id_map:
            return []
        
        # Calculate item similarity if not using item-based method
        if self.method == 'user-based':
            item_similarity = cosine_similarity(self.user_item_matrix.T)
        else:
            item_similarity = self.similarity_matrix
        
        item_idx = self.item_id_map[item_id]
        similarities = item_similarity[item_idx]
        
        # Get top N similar items (excluding the item itself)
        similar_indices = np.argsort(similarities)[::-1][1:top_n+1]
        
        return [(self.reverse_item_map[idx], similarities[idx]) for idx in similar_indices]
