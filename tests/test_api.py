"""
Test suite for REST API endpoints
Run with: pytest test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
import api
from api import app
from utils.data_loader import DataLoader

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
    
    def test_create_interaction(self, monkeypatch, tmp_path):
        """Test create interaction endpoint"""
        # Point the API's data loader at a throwaway directory so this test
        # never writes to the committed data/sample_interactions.json.
        monkeypatch.setattr(api, '_data_loader', DataLoader(data_dir=str(tmp_path)))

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

        # The write must have landed in the temp dir, not the repo's data/.
        written = tmp_path / "sample_interactions.json"
        assert written.exists()
    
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

    def test_workflow_get_recommendations_and_details(self):
        """Test workflow: get recommendations then fetch item details"""
        # 1. Get recommendations
        payload = {
            "user_id": "user_001",
            "top_n": 3
        }
        response = client.post("/api/recommendations", json=payload)
        assert response.status_code == 200
        recs_data = response.json()

        # 2. If we got recommendations, fetch the first item's details
        if recs_data["recommendations"]:
            item = recs_data["recommendations"][0]
            response = client.get(f"/api/items/{item['item_id']}")
            assert response.status_code == 200
            assert response.json()["item_id"] == item["item_id"]


# ==================== Run Tests ====================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
