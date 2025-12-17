"""
Data loading utilities for the recommendation system
"""

import json
import os


class DataLoader:
    def __init__(self, data_dir='data'):
        """
        Initialize the data loader
        
        Args:
            data_dir: Directory containing data files
        """
        self.data_dir = data_dir
    
    def load_users(self, filename='sample_users.json'):
        """
        Load user data from JSON file
        
        Args:
            filename: Name of the users file
            
        Returns:
            List of user dictionaries
        """
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: {filepath} not found. Returning empty list.")
            return []
    
    def load_items(self, filename='sample_restaurants.json'):
        """
        Load restaurant/food item data from JSON file
        
        Args:
            filename: Name of the items file
            
        Returns:
            List of item dictionaries
        """
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: {filepath} not found. Returning empty list.")
            return []
    
    def load_interactions(self, filename='sample_interactions.json'):
        """
        Load user-item interactions from JSON file
        
        Args:
            filename: Name of the interactions file
            
        Returns:
            List of interaction dictionaries
        """
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: {filepath} not found. Returning empty list.")
            return []
    
    def load_all_data(self):
        """
        Load all data files
        
        Returns:
            Tuple of (users, items, interactions)
        """
        users = self.load_users()
        items = self.load_items()
        interactions = self.load_interactions()
        
        return users, items, interactions
    
    def save_users(self, users, filename='sample_users.json'):
        """Save users to JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(users, f, indent=2)
    
    def save_items(self, items, filename='sample_restaurants.json'):
        """Save items to JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(items, f, indent=2)
    
    def save_interactions(self, interactions, filename='sample_interactions.json'):
        """Save interactions to JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(interactions, f, indent=2)
    
    def get_user_by_id(self, users, user_id):
        """Get a specific user by ID"""
        return next((u for u in users if u['user_id'] == user_id), None)
    
    def get_item_by_id(self, items, item_id):
        """Get a specific item by ID"""
        return next((i for i in items if i['item_id'] == item_id), None)
    
    def get_user_interactions(self, interactions, user_id):
        """Get all interactions for a specific user"""
        return [i for i in interactions if i['user_id'] == user_id]
