"""
Content-Based Filtering Recommendation Model
Recommends items based on item features and user preferences
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ContentBasedRecommender:
    def __init__(self):
        """Initialize the content-based recommender"""
        self.item_features = {}
        self.item_profiles = None
        self.user_profiles = {}
        self.item_id_map = {}
        self.reverse_item_map = {}
        self.tfidf_vectorizer = TfidfVectorizer(max_features=100)
        # Memoizes whether a preference set can be matched anywhere in the catalog
        self._satisfiable_cache = {}
        
    def fit(self, items, users, interactions):
        """
        Fit the content-based model
        
        Args:
            items: List of item dictionaries with features
            users: List of user dictionaries with preferences
            interactions: List of user-item interactions
        """
        # Store item features
        self.item_features = {item['item_id']: item for item in items}
        
        # Create item ID mapping
        item_ids = sorted([item['item_id'] for item in items])
        self.item_id_map = {iid: idx for idx, iid in enumerate(item_ids)}
        self.reverse_item_map = {idx: iid for iid, idx in self.item_id_map.items()}
        
        # Create item profiles from text features
        self._create_item_profiles(items)
        
        # Create user profiles based on interactions
        self._create_user_profiles(users, interactions)
    
    def _create_item_profiles(self, items):
        """Create feature vectors for items"""
        # Combine text features for each item
        item_texts = []
        for item_id in sorted(self.item_id_map.keys()):
            item = self.item_features[item_id]
            text_features = []
            
            # Add cuisine
            if 'cuisine' in item:
                text_features.append(item['cuisine'])
            
            # Add dietary tags
            if 'dietary_tags' in item:
                text_features.extend(item['dietary_tags'])
            
            # Add ingredients
            if 'ingredients' in item:
                text_features.extend(item['ingredients'])
            
            # Add category if available
            if 'category' in item:
                text_features.append(item['category'])
            
            item_texts.append(' '.join(text_features))
        
        # Create TF-IDF vectors
        if item_texts:
            self.item_profiles = self.tfidf_vectorizer.fit_transform(item_texts)
        else:
            self.item_profiles = np.array([])
    
    def _create_user_profiles(self, users, interactions):
        """Create user profiles based on their preferences and past interactions"""
        # Group interactions by user
        user_interactions = {}
        for interaction in interactions:
            user_id = interaction['user_id']
            if user_id not in user_interactions:
                user_interactions[user_id] = []
            user_interactions[user_id].append(interaction)
        
        # Create profile for each user
        for user in users:
            user_id = user['user_id']
            
            # Start with zero profile
            if self.item_profiles is not None and len(self.item_profiles.shape) > 1:
                user_profile = np.zeros(self.item_profiles.shape[1])
            else:
                user_profile = np.array([])
            
            # Add weighted contributions from rated items
            if user_id in user_interactions:
                total_weight = 0
                for interaction in user_interactions[user_id]:
                    item_id = interaction['item_id']
                    if item_id in self.item_id_map:
                        item_idx = self.item_id_map[item_id]
                        rating = interaction['rating']
                        weight = rating / 5.0  # Normalize to [0, 1]
                        
                        if len(self.item_profiles.shape) > 1:
                            user_profile += weight * self.item_profiles[item_idx].toarray().flatten()
                        total_weight += weight
                
                if total_weight > 0:
                    user_profile /= total_weight
            
            self.user_profiles[user_id] = user_profile
    
    def predict_rating(self, user_id, item_id):
        """
        Predict rating for a user-item pair
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            
        Returns:
            Predicted rating (0-5 scale)
        """
        if user_id not in self.user_profiles or item_id not in self.item_id_map:
            return 0.0
        
        user_profile = self.user_profiles[user_id]
        item_idx = self.item_id_map[item_id]
        
        if len(user_profile) == 0 or self.item_profiles is None:
            return 0.0
        
        # Calculate cosine similarity
        item_vector = self.item_profiles[item_idx].toarray().flatten()
        similarity = cosine_similarity(
            user_profile.reshape(1, -1),
            item_vector.reshape(1, -1)
        )[0][0]
        
        # Convert similarity to rating scale (0-5)
        rating = (similarity + 1) * 2.5  # Maps [-1, 1] to [0, 5]
        return max(0, min(5, rating))
    
    def check_dietary_compatibility(self, user_id, item_id, users):
        """
        Check if an item is compatible with user's dietary restrictions
        
        Args:
            user_id: User identifier
            item_id: Item identifier
            users: List of user dictionaries
            
        Returns:
            Boolean indicating compatibility
        """
        user = next((u for u in users if u['user_id'] == user_id), None)
        if not user or item_id not in self.item_features:
            return True

        item = self.item_features[item_id]

        # Hard rejects: allergies and disliked ingredients are never served
        allergies = user.get('allergies', [])
        ingredients = [i.lower() for i in item.get('ingredients', [])]
        for allergy in allergies:
            if allergy.lower() in ingredients:
                return False

        dislikes = user.get('disliked_ingredients', [])
        for dislike in dislikes:
            if dislike.lower() in ingredients:
                return False

        # Soft filter: a dietary preference must match at least one of the item's
        # tags. An item is only rejected when the preference is actually
        # satisfiable in the catalog — otherwise (e.g. a 'paleo' preference with
        # no paleo-tagged item) every candidate would be filtered out and the
        # user would get nothing.
        prefs = [p for p in user.get('dietary_preferences', []) if p != 'none']
        if not prefs:
            return True
        item_tags = item.get('dietary_tags', [])
        if any(p in item_tags for p in prefs):
            return True
        return not self._preferences_satisfiable(user_id, prefs)

    def _preferences_satisfiable(self, user_id, prefs):
        """Whether any item in the catalog matches at least one of the prefs"""
        key = f"{user_id}|{','.join(sorted(prefs))}"
        if key not in self._satisfiable_cache:
            satisfiable = any(
                any(p in item.get('dietary_tags', []) for p in prefs)
                for item in self.item_features.values()
            )
            self._satisfiable_cache[key] = satisfiable
        return self._satisfiable_cache[key]
    
    def recommend(self, user_id, users, top_n=10, filter_dietary=True):
        """
        Generate recommendations for a user
        
        Args:
            user_id: User identifier
            users: List of user dictionaries
            top_n: Number of recommendations to return
            filter_dietary: Whether to filter by dietary restrictions
            
        Returns:
            List of (item_id, predicted_rating) tuples
        """
        if user_id not in self.user_profiles:
            return []
        
        predictions = []
        
        for item_id in self.item_features.keys():
            # Check dietary compatibility
            if filter_dietary and not self.check_dietary_compatibility(user_id, item_id, users):
                continue
            
            predicted_rating = self.predict_rating(user_id, item_id)
            predictions.append((item_id, predicted_rating))
        
        # Sort by predicted rating
        predictions.sort(key=lambda x: x[1], reverse=True)
        return predictions[:top_n]
    
    def get_similar_items(self, item_id, top_n=5):
        """
        Find items similar to a given item
        
        Args:
            item_id: Item identifier
            top_n: Number of similar items to return
            
        Returns:
            List of (item_id, similarity_score) tuples
        """
        if item_id not in self.item_id_map or self.item_profiles is None:
            return []
        
        item_idx = self.item_id_map[item_id]
        item_vector = self.item_profiles[item_idx]
        
        # Calculate similarity with all items
        similarities = cosine_similarity(item_vector, self.item_profiles).flatten()
        
        # Get top N similar items (excluding the item itself)
        similar_indices = np.argsort(similarities)[::-1][1:top_n+1]
        
        return [(self.reverse_item_map[idx], similarities[idx]) for idx in similar_indices]
