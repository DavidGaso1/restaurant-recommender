"""
Food model for the application
"""

from pydantic import BaseModel, Field
from typing import List, Optional

class FoodItem(BaseModel):
    id: str = Field(..., description="Unique identifier for the food item")
    name: str = Field(..., description="Name of the food")
    image_url: Optional[str] = Field(None, description="URL to the food image")
    short_description: Optional[str] = Field(None, description="Brief description of the food")
    diet_link: Optional[str] = Field(None, description="Link to the diet page for this food")

class FoodListResponse(BaseModel):
    foods: List[FoodItem]
