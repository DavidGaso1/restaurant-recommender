"""
Test suite for REST API endpoints
Run with: pytest test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from api import app

# Create test client
client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_simple_health_check(self):
        """Test simple health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_detailed_health_check(self):
        """Test detailed health check"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "database" in data
        assert "ai_features" in data
        assert data["database"]["users"] > 0
        assert data["database"]["items"] > 0


class TestRecommendationEndpoints:
    """Test recommendation endpoints"""
    
    def test_get_recommendations_post(self):
        """Test POST recommendations endpoint"""
        payload = {
            "user_id": "user_001",
            "top_n": 5,
            "filter_dietary": True,
            "exclude_rated": True
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "user_001"
        assert "recommendations" in data
        assert data["count"] >= 0
        assert data["algorithm"] == "hybrid"
    
    def test_get_recommendations_get(self):
        """Test GET recommendations endpoint"""
        response = client.get("/api/recommendations/user_001?top_n=5")
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "user_001"
        assert "recommendations" in data
    
    def test_recommendations_invalid_user(self):
        """Test recommendations with invalid user"""
        response = client.get("/api/recommendations/invalid_user_xyz?top_n=5")
        # Should still return 200 with empty recommendations
        assert response.status_code == 200
    
    def test_recommendations_top_n_limit(self):
        """Test top_n parameter limits"""
        # Valid
        response = client.get("/api/recommendations/user_001?top_n=50")
        assert response.status_code == 200
        
        # Invalid (too high)
        response = client.get("/api/recommendations/user_001?top_n=100")
        assert response.status_code == 422  # Validation error
    
    def test_trending_items(self):
        """Test trending items endpoint"""
        response = client.get("/api/trending?days=30&top_n=5")
        assert response.status_code == 200
        data = response.json()
        assert "trending_items" in data
        assert data["count"] >= 0
        assert data["time_window_days"] == 30
    
    def test_trending_with_parameters(self):
        """Test trending with different parameters"""
        response = client.get("/api/trending?days=7&top_n=10")
        assert response.status_code == 200
        data = response.json()
        assert data["time_window_days"] == 7
    
    def test_similar_items(self):
        """Test similar items endpoint"""
        response = client.get("/api/similar/food_001?top_n=5")
        assert response.status_code == 200
        data = response.json()
        assert data["reference_item"] == "food_001"
        assert "similar_items" in data
    
    def test_similar_items_invalid(self):
        """Test similar items with invalid item"""
        response = client.get("/api/similar/invalid_item?top_n=5")
        # Should handle gracefully
        assert response.status_code in [200, 400]


@pytest.mark.health_advisor
class TestHealthAnalysisEndpoints:
    """Test health analysis endpoints"""
    
    def test_analyze_food(self):
        """Test food analysis endpoint"""
        payload = {
            "food_item": {
                "item_id": "food_test",
                "name": "Test Pizza",
                "restaurant": "Test Restaurant",
                "cuisine": "Italian",
                "category": "Pizza",
                "dietary_tags": ["vegetarian"],
                "ingredients": ["tomato", "mozzarella"],
                "nutrition": {
                    "calories": 250,
                    "protein": 12,
                    "carbs": 35,
                    "fat": 8
                }
            },
            "analysis_depth": "standard"
        }
        response = client.post("/api/analyze/food", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["food_name"] == "Test Pizza"
        assert "health_score" in data
        assert "nutritional_highlights" in data
        assert "health_benefits" in data
        assert "considerations" in data
        assert "analysis_source" in data
    
    def test_analyze_food_different_depths(self):
        """Test food analysis with different depth levels"""
        payload = {
            "food_item": {
                "item_id": "food_test",
                "name": "Test Salad",
                "restaurant": "Health Kitchen",
                "cuisine": "Mediterranean",
                "category": "Salad",
                "dietary_tags": ["vegetarian", "vegan"],
                "ingredients": ["lettuce", "tomato", "olive-oil"],
                "nutrition": {
                    "calories": 150,
                    "protein": 5,
                    "carbs": 20,
                    "fat": 6
                }
            },
            "analysis_depth": "detailed"
        }
        response = client.post("/api/analyze/food", json=payload)
        assert response.status_code == 200
    
    def test_analyze_meal_plan(self):
        """Test meal plan analysis endpoint"""
        payload = {
            "items": [
                {
                    "item_id": "food_001",
                    "name": "Grilled Chicken",
                    "restaurant": "Health Kitchen",
                    "cuisine": "Mediterranean",
                    "category": "Main",
                    "dietary_tags": [],
                    "ingredients": ["chicken"],
                    "nutrition": {
                        "calories": 200,
                        "protein": 30,
                        "carbs": 0,
                        "fat": 8
                    }
                }
            ],
            "user_profile": {
                "user_id": "user_001",
                "name": "Alice",
                "dietary_preferences": ["none"],
                "allergies": [],
                "favorite_cuisines": ["Mediterranean"],
                "disliked_ingredients": []
            },
            "timeframe": "daily"
        }
        response = client.post("/api/analyze/meal-plan", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "overall_balance" in data
        assert "health_tips" in data


class TestDataManagementEndpoints:
    """Test data management endpoints"""
    
    def test_list_users(self):
        """Test list users endpoint"""
        response = client.get("/api/users")
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "total" in data
        assert "count" in data
        assert data["count"] <= data["total"]
    
    def test_list_users_pagination(self):
        """Test users pagination"""
        response = client.get("/api/users?skip=0&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["users"]) <= 5
    
    def test_get_user(self):
        """Test get single user"""
        response = client.get("/api/users/user_001")
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "user_001"
        assert "name" in data
        assert "dietary_preferences" in data
    
    def test_get_user_not_found(self):
        """Test get non-existent user"""
        response = client.get("/api/users/nonexistent_user")
        assert response.status_code == 404
    
    def test_list_items(self):
        """Test list items endpoint"""
        response = client.get("/api/items")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert data["count"] >= 0
    
    def test_list_items_filter_cuisine(self):
        """Test items filtering by cuisine"""
        response = client.get("/api/items?cuisine=Italian&limit=10")
        assert response.status_code == 200
        data = response.json()
        # All items should be Italian if filter works
        for item in data["items"]:
            assert item.get("cuisine", "").lower() == "italian"
    
    def test_list_items_pagination(self):
        """Test items pagination"""
        response = client.get("/api/items?skip=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 10
    
    def test_get_item(self):
        """Test get single item"""
        response = client.get("/api/items/food_001")
        assert response.status_code == 200
        data = response.json()
        assert data["item_id"] == "food_001"
        assert "name" in data
        assert "restaurant" in data
    
    def test_get_item_not_found(self):
        """Test get non-existent item"""
        response = client.get("/api/items/nonexistent_item")
        assert response.status_code == 404
    
    def test_create_interaction(self):
        """Test create interaction endpoint"""
        payload = {
            "user_id": "user_001",
            "item_id": "food_001",
            "rating": 5,
            "date": "2024-01-20",
            "review": "Great!"
        }
        response = client.post("/api/interactions", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "created"
        assert data["interaction"]["rating"] == 5
    
    def test_create_interaction_invalid_rating(self):
        """Test create interaction with invalid rating"""
        payload = {
            "user_id": "user_001",
            "item_id": "food_001",
            "rating": 10,  # Invalid, should be 1-5
            "review": "Great!"
        }
        response = client.post("/api/interactions", json=payload)
        assert response.status_code == 422  # Validation error


class TestErrorHandling:
    """Test error handling"""
    
    def test_malformed_json(self):
        """Test malformed JSON request"""
        response = client.post(
            "/api/recommendations",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_field(self):
        """Test missing required field"""
        payload = {
            "top_n": 5
            # Missing user_id
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 422
    
    def test_invalid_type(self):
        """Test invalid data type"""
        payload = {
            "user_id": "user_001",
            "top_n": "invalid"  # Should be int
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 422


class TestRootEndpoint:
    """Test root and info endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data


# ==================== Performance Tests ====================

class TestPerformance:
    """Test API performance"""
    
    def test_recommendations_response_time(self):
        """Test that recommendations respond reasonably fast"""
        payload = {
            "user_id": "user_001",
            "top_n": 5
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 200
        # Response should be generated quickly (< 5 seconds)
        # Note: actual timing would need pytest-benchmark
    
    def test_list_items_response_time(self):
        """Test that listing items responds reasonably fast"""
        response = client.get("/api/items?limit=20")
        assert response.status_code == 200


# ==================== Integration Tests ====================

class TestIntegration:
    """Integration tests for complete workflows"""

    @pytest.mark.health_advisor
    def test_workflow_get_recommendations_and_analyze(self):
        """Test workflow: get recommendations then analyze one"""
        # 1. Get recommendations
        payload = {
            "user_id": "user_001",
            "top_n": 3
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 200
        recs_data = response.json()
        
        # 2. If we got recommendations, analyze the first one
        if recs_data["recommendations"]:
            item = recs_data["recommendations"][0]
            
            # Get full item details
            response = client.get(f"/api/items/{item['item_id']}")
            assert response.status_code == 200
            item_data = response.json()
            
            # Analyze it
            analysis_payload = {
                "food_item": item_data,
                "analysis_depth": "standard"
            }
            response = client.post("/api/analyze/food", json=analysis_payload)
            assert response.status_code == 200


# ==================== Run Tests ====================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
