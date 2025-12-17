"""
Data preprocessing utilities
"""

import numpy as np
from datetime import datetime


class DataPreprocessor:
    @staticmethod
    def normalize_ratings(interactions, min_rating=1, max_rating=5):
        """
        Normalize ratings to 0-1 scale
        
        Args:
            interactions: List of interaction dictionaries
            min_rating: Minimum rating value
            max_rating: Maximum rating value
            
        Returns:
            List of interactions with normalized ratings
        """
        normalized = []
        for interaction in interactions:
            normalized_interaction = interaction.copy()
            rating = interaction['rating']
            normalized_rating = (rating - min_rating) / (max_rating - min_rating)
            normalized_interaction['normalized_rating'] = normalized_rating
            normalized.append(normalized_interaction)
        
        return normalized
    
    @staticmethod
    def filter_cold_start_users(users, interactions, min_interactions=3):
        """
        Filter out users with too few interactions (cold start problem)
        
        Args:
            users: List of user dictionaries
            interactions: List of interaction dictionaries
            min_interactions: Minimum number of interactions required
            
        Returns:
            Filtered list of users
        """
        # Count interactions per user
        user_interaction_counts = {}
        for interaction in interactions:
            user_id = interaction['user_id']
            user_interaction_counts[user_id] = user_interaction_counts.get(user_id, 0) + 1
        
        # Filter users
        filtered_users = [
            user for user in users
            if user_interaction_counts.get(user['user_id'], 0) >= min_interactions
        ]
        
        return filtered_users
    
    @staticmethod
    def filter_cold_start_items(items, interactions, min_interactions=3):
        """
        Filter out items with too few interactions
        
        Args:
            items: List of item dictionaries
            interactions: List of interaction dictionaries
            min_interactions: Minimum number of interactions required
            
        Returns:
            Filtered list of items
        """
        # Count interactions per item
        item_interaction_counts = {}
        for interaction in interactions:
            item_id = interaction['item_id']
            item_interaction_counts[item_id] = item_interaction_counts.get(item_id, 0) + 1
        
        # Filter items
        filtered_items = [
            item for item in items
            if item_interaction_counts.get(item['item_id'], 0) >= min_interactions
        ]
        
        return filtered_items
    
    @staticmethod
    def add_time_weights(interactions, decay_factor=0.95):
        """
        Add time-based weights to interactions (recent interactions weighted more)
        
        Args:
            interactions: List of interaction dictionaries
            decay_factor: Decay factor for older interactions (0-1)
            
        Returns:
            List of interactions with time weights
        """
        if not interactions:
            return []
        
        # Parse timestamps
        timestamped_interactions = []
        for interaction in interactions:
            if 'timestamp' in interaction:
                try:
                    timestamp = datetime.fromisoformat(interaction['timestamp'].replace('Z', '+00:00'))
                    timestamped_interactions.append((timestamp, interaction))
                except:
                    timestamped_interactions.append((datetime.now(), interaction))
            else:
                timestamped_interactions.append((datetime.now(), interaction))
        
        # Sort by timestamp
        timestamped_interactions.sort(key=lambda x: x[0])
        
        # Calculate time weights
        weighted_interactions = []
        max_timestamp = timestamped_interactions[-1][0]
        
        for timestamp, interaction in timestamped_interactions:
            time_diff_days = (max_timestamp - timestamp).days
            time_weight = decay_factor ** (time_diff_days / 30)  # Decay per month
            
            weighted_interaction = interaction.copy()
            weighted_interaction['time_weight'] = time_weight
            weighted_interactions.append(weighted_interaction)
        
        return weighted_interactions
    
    @staticmethod
    def extract_features(items):
        """
        Extract and encode features from items
        
        Args:
            items: List of item dictionaries
            
        Returns:
            Dictionary mapping item_id to feature vector
        """
        features = {}
        
        # Get all unique values for categorical features
        all_cuisines = set()
        all_tags = set()
        all_ingredients = set()
        
        for item in items:
            if 'cuisine' in item:
                all_cuisines.add(item['cuisine'])
            if 'dietary_tags' in item:
                all_tags.update(item['dietary_tags'])
            if 'ingredients' in item:
                all_ingredients.update(item['ingredients'])
        
        # Create feature vectors
        for item in items:
            feature_vector = []
            
            # One-hot encode cuisine
            for cuisine in sorted(all_cuisines):
                feature_vector.append(1 if item.get('cuisine') == cuisine else 0)
            
            # Multi-hot encode dietary tags
            for tag in sorted(all_tags):
                feature_vector.append(1 if tag in item.get('dietary_tags', []) else 0)
            
            # Numerical features
            nutrition = item.get('nutrition', {})
            feature_vector.append(nutrition.get('calories', 0) / 1000)  # Normalize
            feature_vector.append(nutrition.get('protein', 0) / 100)
            feature_vector.append(nutrition.get('carbs', 0) / 100)
            feature_vector.append(nutrition.get('fat', 0) / 100)
            
            features[item['item_id']] = np.array(feature_vector)
        
        return features
    
    @staticmethod
    def handle_missing_data(items):
        """
        Handle missing data in item attributes
        
        Args:
            items: List of item dictionaries
            
        Returns:
            List of items with missing data handled
        """
        cleaned_items = []
        
        for item in items:
            cleaned_item = item.copy()
            
            # Set defaults for missing fields
            if 'cuisine' not in cleaned_item:
                cleaned_item['cuisine'] = 'Unknown'
            
            if 'dietary_tags' not in cleaned_item:
                cleaned_item['dietary_tags'] = []
            
            if 'ingredients' not in cleaned_item:
                cleaned_item['ingredients'] = []
            
            if 'nutrition' not in cleaned_item:
                cleaned_item['nutrition'] = {
                    'calories': 0,
                    'protein': 0,
                    'carbs': 0,
                    'fat': 0
                }
            
            cleaned_items.append(cleaned_item)
        
        return cleaned_items
    
    @staticmethod
    def split_train_test(interactions, test_ratio=0.2, random_seed=42):
        """
        Split interactions into train and test sets
        
        Args:
            interactions: List of interaction dictionaries
            test_ratio: Ratio of test set (0-1)
            random_seed: Random seed for reproducibility
            
        Returns:
            Tuple of (train_interactions, test_interactions)
        """
        np.random.seed(random_seed)
        
        # Shuffle interactions
        shuffled = interactions.copy()
        np.random.shuffle(shuffled)
        
        # Split
        split_idx = int(len(shuffled) * (1 - test_ratio))
        train = shuffled[:split_idx]
        test = shuffled[split_idx:]
        
        return train, test
