"""
Dynamic Prompt Builder for AI Health Advisor
Generates context-aware prompts for food analysis, meal planning, and diet consultation
"""

from typing import Union, List, Optional, Dict, Any
from enum import Enum


class PromptType(Enum):
    """Types of prompts the health advisor can generate"""
    FOOD_ANALYSIS = "food_analysis"
    MEAL_PLAN = "meal_plan"
    DIET_CONSULTATION = "diet_consultation"
    NUTRITION_COMPARISON = "nutrition_comparison"
    RECIPE_SUGGESTION = "recipe_suggestion"
    ALLERGEN_CHECK = "allergen_check"


class HealthAdvisorPromptBuilder:
    """Builds dynamic, context-aware prompts for health and nutrition AI queries"""
    
    def __init__(self):
        """Initialize the prompt builder with base configurations"""
        self.base_roles = {
            PromptType.FOOD_ANALYSIS: "an expert nutritionist and registered dietitian with 15+ years of experience in food science and health optimization",
            PromptType.MEAL_PLAN: "a certified meal planning specialist and nutrition coach who creates personalized dietary strategies",
            PromptType.DIET_CONSULTATION: "a compassionate nutrition counselor and health advisor who provides evidence-based dietary guidance",
            PromptType.NUTRITION_COMPARISON: "a food science expert specializing in comparative nutritional analysis",
            PromptType.RECIPE_SUGGESTION: "a creative nutritionist and culinary consultant who designs healthy, delicious recipes",
            PromptType.ALLERGEN_CHECK: "a specialized allergen safety consultant and dietary restriction expert"
        }
        
        self.base_constraints = [
            "Provide accurate, evidence-based nutritional information",
            "Be concise and practical - prioritize actionable insights",
            "Use clear, jargon-free language accessible to all users",
            "Never provide medical diagnosis or treatment advice",
            "Always consider food safety and allergen concerns",
            "Respect cultural and religious dietary practices",
            "Acknowledge when information is uncertain or requires professional consultation"
        ]
        
        self.tone_guidelines = [
            "Professional yet friendly and approachable",
            "Empathetic and non-judgmental about food choices",
            "Encouraging and motivational without being pushy",
            "Balanced - avoid extreme dietary dogma",
            "Educational - help users understand the 'why' behind recommendations"
        ]
    
    def build_food_analysis_prompt(
        self,
        food_item: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]] = None,
        analysis_depth: str = "standard"  # standard, detailed, quick
    ) -> str:
        """
        Build a prompt for analyzing a specific food item
        
        Args:
            food_item: Dictionary with food information
            user_profile: Optional user profile for personalization
            analysis_depth: Level of detail (quick, standard, detailed)
            
        Returns:
            Formatted prompt string
        """
        config = {
            "role": self.base_roles[PromptType.FOOD_ANALYSIS],
            "instruction": self._get_food_analysis_instruction(analysis_depth),
            "context": self._build_food_context(food_item),
            "output_constraints": self.base_constraints + [
                "Provide a health score from 0-100 with clear justification",
                "Highlight both benefits AND potential concerns",
                "Keep total response under 500 words"
            ],
            "style_or_tone": self.tone_guidelines,
            "output_format": self._get_food_analysis_format(analysis_depth)
        }
        
        # Add user personalization if available
        if user_profile:
            config["context"] += "\n\n" + self._build_user_context(user_profile)
        
        return self._construct_prompt(config)
    
    def build_meal_plan_prompt(
        self,
        recommended_items: List[Dict[str, Any]],
        user_profile: Dict[str, Any],
        timeframe: str = "daily"  # daily, weekly, monthly
    ) -> str:
        """
        Build a prompt for analyzing a meal plan
        
        Args:
            recommended_items: List of recommended food items
            user_profile: User profile dictionary
            timeframe: Timeframe for the meal plan
            
        Returns:
            Formatted prompt string
        """
        config = {
            "role": self.base_roles[PromptType.MEAL_PLAN],
            "instruction": f"Analyze the following {timeframe} meal plan and provide comprehensive dietary advice tailored to the user's profile.",
            "context": self._build_meal_plan_context(recommended_items, user_profile, timeframe),
            "output_constraints": self.base_constraints + [
                f"Focus on {timeframe} nutritional balance and variety",
                "Identify potential nutritional gaps or excesses",
                "Provide 3-5 actionable, specific recommendations"
            ],
            "style_or_tone": self.tone_guidelines,
            "output_format": [
                "1. Overall Nutritional Assessment (2-3 sentences)",
                "2. Macronutrient Balance Analysis",
                "3. Key Strengths of this meal plan (2-3 points)",
                "4. Areas for Improvement (2-3 points)",
                "5. Practical Action Steps (3-5 specific tips)",
                "6. Long-term Health Impact"
            ],
            "goal": f"Help the user understand if this {timeframe} meal plan supports their health goals and dietary needs"
        }
        
        return self._construct_prompt(config)
    
    def build_diet_consultation_prompt(
        self,
        user_question: str,
        user_profile: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        available_foods: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Build a prompt for interactive diet consultation chat
        
        Args:
            user_question: The user's question
            user_profile: Optional user profile
            conversation_history: Optional previous conversation for context
            available_foods: Optional list of available foods to recommend
            
        Returns:
            Formatted prompt string
        """
        config = {
            "role": self.base_roles[PromptType.DIET_CONSULTATION],
            "instruction": "Answer the user's nutrition or diet-related question with accurate, helpful information.",
            "context": self._build_consultation_context(user_question, user_profile, conversation_history, available_foods),
            "output_constraints": self.base_constraints + [
                "If the question is medical, recommend consulting a healthcare provider",
                "Provide sources or reasoning for nutritional claims when relevant",
                "Ask clarifying questions if the query is ambiguous",
                "Keep responses focused and relevant to the question",
                "CRITICAL: If the user asks for food recommendations, YOU MUST prioritize recommending items from the 'Available Foods in App' list if they are relevant.",
                "When recommending an available food, ALWAYS include its name and the link provided in the context.",
                "Keep greetings and chit-chat extremely short and simple.",
                "CRITICAL: All food and diet recommendations MUST be strictly based on the user's current diet plan and health goals."
            ],
            "style_or_tone": self.tone_guidelines + [
                "Conversational and natural",
                "Show continuity with previous conversation if applicable"
            ],
            "output_format": "Natural conversational response appropriate to the question type"
        }
        
        return self._construct_prompt(config)
    
    def build_nutrition_comparison_prompt(
        self,
        items_to_compare: List[Dict[str, Any]],
        comparison_criteria: Optional[List[str]] = None,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Build a prompt for comparing multiple food items
        
        Args:
            items_to_compare: List of food items to compare (2-5 items)
            comparison_criteria: Specific aspects to compare (calories, protein, etc.)
            user_profile: Optional user profile for personalized comparison
            
        Returns:
            Formatted prompt string
        """
        if len(items_to_compare) < 2:
            raise ValueError("Need at least 2 items to compare")
        
        food_names = [item.get('name', 'Unknown') for item in items_to_compare]
        
        config = {
            "role": self.base_roles[PromptType.NUTRITION_COMPARISON],
            "instruction": f"Compare these {len(items_to_compare)} food items: {', '.join(food_names)}. Provide a clear, objective nutritional comparison.",
            "context": self._build_comparison_context(items_to_compare, comparison_criteria),
            "output_constraints": self.base_constraints + [
                "Be objective - don't label foods as 'good' or 'bad'",
                "Consider context - different foods serve different purposes",
                "Provide a clear winner recommendation only if requested"
            ],
            "style_or_tone": self.tone_guidelines,
            "output_format": [
                "1. Quick Summary (Which item wins in key categories)",
                "2. Detailed Nutritional Breakdown (side-by-side comparison)",
                "3. Health Highlights for each item",
                "4. Best Use Cases (When to choose each option)",
                "5. Final Recommendation based on user profile"
            ]
        }
        
        if user_profile:
            config["goal"] = f"Determine which option best aligns with the user's goals: {', '.join(user_profile.get('health_goals', ['general health']))}"
        
        return self._construct_prompt(config)
    
    def build_recipe_suggestion_prompt(
        self,
        target_nutrition: Dict[str, Any],
        user_profile: Dict[str, Any],
        meal_type: str = "any",  # breakfast, lunch, dinner, snack, any
        cuisine_preference: Optional[str] = None
    ) -> str:
        """
        Build a prompt for suggesting recipes based on nutritional goals
        
        Args:
            target_nutrition: Target nutritional values
            user_profile: User profile with preferences and restrictions
            meal_type: Type of meal to suggest
            cuisine_preference: Optional cuisine preference
            
        Returns:
            Formatted prompt string
        """
        config = {
            "role": self.base_roles[PromptType.RECIPE_SUGGESTION],
            "instruction": f"Suggest a delicious, healthy {meal_type} recipe that meets the specified nutritional targets and user preferences.",
            "context": self._build_recipe_context(target_nutrition, user_profile, meal_type, cuisine_preference),
            "output_constraints": self.base_constraints + [
                "Recipe must be practical and achievable for home cooking",
                "Include approximate prep and cook time",
                "List all major allergens clearly",
                "Provide realistic portion sizes"
            ],
            "style_or_tone": self.tone_guidelines + [
                "Inspiring and appetizing - make it sound delicious",
                "Clear and easy to follow"
            ],
            "output_format": [
                "1. Recipe Name",
                "2. Brief Description (2 sentences)",
                "3. Nutritional Highlights",
                "4. Ingredients List",
                "5. Simple Step-by-Step Instructions",
                "6. Nutritional Information per Serving",
                "7. Substitution Suggestions (for common allergens/preferences)"
            ]
        }
        
        return self._construct_prompt(config)
    
    def build_allergen_check_prompt(
        self,
        food_item: Dict[str, Any],
        user_allergies: List[str],
        severity_level: str = "strict"  # strict, moderate, mild
    ) -> str:
        """
        Build a prompt for comprehensive allergen safety checking
        
        Args:
            food_item: Food item to check
            user_allergies: List of user's allergies
            severity_level: How strict the check should be
            
        Returns:
            Formatted prompt string
        """
        config = {
            "role": self.base_roles[PromptType.ALLERGEN_CHECK],
            "instruction": f"Perform a {severity_level} allergen safety check on this food item for the specified allergies.",
            "context": self._build_allergen_context(food_item, user_allergies, severity_level),
            "output_constraints": self.base_constraints + [
                " CRITICAL: Always err on the side of caution with allergens",
                "Clearly state if information is incomplete or uncertain",
                "Consider cross-contamination risks",
                "Flag hidden sources of allergens in ingredients",
                "Provide a clear SAFE/UNSAFE/UNCERTAIN verdict"
            ],
            "style_or_tone": [
                "Serious and safety-focused",
                "Clear and unambiguous",
                "Empathetic to allergy concerns"
            ],
            "output_format": [
                "1. SAFETY VERDICT: [SAFE/UNSAFE/UNCERTAIN]",
                "2. Allergen Analysis (for each user allergy)",
                "3. Potential Hidden Allergens",
                "4. Cross-Contamination Risks",
                "5. Safe Alternatives (if unsafe)",
                "6. Precautions to Take"
            ]
        }
        
        return self._construct_prompt(config)
    
    # Helper methods for building context sections
    
    def _build_food_context(self, food_item: Dict[str, Any]) -> str:
        """Build context section for food analysis"""
        nutrition = food_item.get('nutrition', {})
        dietary_tags = food_item.get('dietary_tags', [])
        ingredients = food_item.get('ingredients', [])
        
        context_parts = [
            f"**Food Item:** {food_item.get('name', 'Unknown')}",
            f"**Cuisine:** {food_item.get('cuisine', 'Not specified')}"
        ]
        
        if nutrition:
            context_parts.append("**Nutritional Information:**")
            context_parts.append(f"- Calories: {nutrition.get('calories', 'N/A')} kcal")
            context_parts.append(f"- Protein: {nutrition.get('protein', 'N/A')}g")
            context_parts.append(f"- Carbohydrates: {nutrition.get('carbs', 'N/A')}g")
            context_parts.append(f"- Fat: {nutrition.get('fat', 'N/A')}g")
            if nutrition.get('fiber'):
                context_parts.append(f"- Fiber: {nutrition.get('fiber')}g")
        
        if dietary_tags:
            context_parts.append(f"**Dietary Tags:** {', '.join(dietary_tags)}")
        
        if ingredients:
            context_parts.append(f"**Key Ingredients:** {', '.join(ingredients[:10])}")
        
        return "\n".join(context_parts)
    
    def _build_user_context(self, user_profile: Dict[str, Any]) -> str:
        """Build context section for user profile"""
        context_parts = ["**User Profile:**"]
        
        if dietary_prefs := user_profile.get('dietary_preferences', []):
            context_parts.append(f"- Dietary Preferences: {', '.join(dietary_prefs)}")
        
        if allergies := user_profile.get('allergies', []):
            context_parts.append(f"- ⚠️ Allergies: {', '.join(allergies)}")
        
        if health_goals := user_profile.get('health_goals', []):
            context_parts.append(f"- Health Goals: {', '.join(health_goals)}")
        
        if restrictions := user_profile.get('dietary_restrictions', []):
            context_parts.append(f"- Dietary Restrictions: {', '.join(restrictions)}")
        
        if activity_level := user_profile.get('activity_level'):
            context_parts.append(f"- Activity Level: {activity_level}")

        if current_plan := user_profile.get('current_plan'):
            context_parts.append(f"- Current Diet Plan: {current_plan.get('type')} ({current_plan.get('dailyCalories')} kcal/day, Goal: {current_plan.get('goal')})")
        
        return "\n".join(context_parts)
    
    def _build_meal_plan_context(
        self,
        recommended_items: List[Dict[str, Any]],
        user_profile: Dict[str, Any],
        timeframe: str
    ) -> str:
        """Build context for meal plan analysis"""
        from collections import defaultdict
        
        # Aggregate nutrition
        total_nutrition = defaultdict(float)
        food_names = []
        
        for item in recommended_items[:10]:  # Limit to 10 items for context
            food_names.append(item.get('name', 'Unknown'))
            nutrition = item.get('nutrition', {})
            for nutrient, value in nutrition.items():
                try:
                    total_nutrition[nutrient] += float(value)
                except (ValueError, TypeError):
                    continue
        
        context_parts = [
            f"**{timeframe.capitalize()} Meal Plan:**",
            f"Foods: {', '.join(food_names)}",
            "",
            "**Aggregate Nutritional Information:**",
            f"- Total Calories: {total_nutrition.get('calories', 0):.0f} kcal",
            f"- Total Protein: {total_nutrition.get('protein', 0):.1f}g",
            f"- Total Carbohydrates: {total_nutrition.get('carbs', 0):.1f}g",
            f"- Total Fat: {total_nutrition.get('fat', 0):.1f}g",
            "",
            self._build_user_context(user_profile)
        ]
        
        return "\n".join(context_parts)
    
    def _build_consultation_context(
        self,
        user_question: str,
        user_profile: Optional[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]],
        available_foods: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """Build context for diet consultation"""
        context_parts = [f"**User Question:** {user_question}"]
        
        if available_foods:
            context_parts.append("")
            context_parts.append("**Available Foods in App (Prioritize these):**")
            for food in available_foods:
                name = food.get('name', 'Unknown')
                desc = food.get('short_description', '')
                link = food.get('diet_link', '')
                context_parts.append(f"- {name}: {desc} (Link: {link})")
        
        if user_profile:
            context_parts.append("")
            context_parts.append(self._build_user_context(user_profile))
        
        if conversation_history and len(conversation_history) > 0:
            context_parts.append("")
            context_parts.append("**Recent Conversation:**")
            for i, exchange in enumerate(conversation_history[-3:], 1):  # Last 3 exchanges
                role = exchange.get('role', 'unknown')
                content = exchange.get('content', '')
                context_parts.append(f"{i}. {role.capitalize()}: {content[:100]}...")
        
        return "\n".join(context_parts)
    
    def _build_comparison_context(
        self,
        items_to_compare: List[Dict[str, Any]],
        comparison_criteria: Optional[List[str]]
    ) -> str:
        """Build context for nutrition comparison"""
        context_parts = ["**Items to Compare:**"]
        
        for i, item in enumerate(items_to_compare, 1):
            nutrition = item.get('nutrition', {})
            context_parts.append(f"\n**{i}. {item.get('name', 'Unknown')}**")
            context_parts.append(f"- Calories: {nutrition.get('calories', 'N/A')} kcal")
            context_parts.append(f"- Protein: {nutrition.get('protein', 'N/A')}g")
            context_parts.append(f"- Carbs: {nutrition.get('carbs', 'N/A')}g")
            context_parts.append(f"- Fat: {nutrition.get('fat', 'N/A')}g")
            
            if dietary_tags := item.get('dietary_tags', []):
                context_parts.append(f"- Tags: {', '.join(dietary_tags)}")
        
        if comparison_criteria:
            context_parts.append(f"\n**Focus Comparison On:** {', '.join(comparison_criteria)}")
        
        return "\n".join(context_parts)
    
    def _build_recipe_context(
        self,
        target_nutrition: Dict[str, Any],
        user_profile: Dict[str, Any],
        meal_type: str,
        cuisine_preference: Optional[str]
    ) -> str:
        """Build context for recipe suggestions"""
        context_parts = [
            f"**Target Meal Type:** {meal_type}",
            "",
            "**Target Nutritional Goals:**"
        ]
        
        for nutrient, target in target_nutrition.items():
            context_parts.append(f"- {nutrient.capitalize()}: {target}")
        
        context_parts.append("")
        context_parts.append(self._build_user_context(user_profile))
        
        if cuisine_preference:
            context_parts.append(f"\n**Preferred Cuisine:** {cuisine_preference}")
        
        return "\n".join(context_parts)
    
    def _build_allergen_context(
        self,
        food_item: Dict[str, Any],
        user_allergies: List[str],
        severity_level: str
    ) -> str:
        """Build context for allergen checking"""
        context_parts = [
            self._build_food_context(food_item),
            "",
            "** USER ALLERGIES:**",
            ", ".join(f"**{allergy}**" for allergy in user_allergies),
            "",
            f"**Safety Check Level:** {severity_level.upper()}"
        ]
        
        return "\n".join(context_parts)
    
    def _get_food_analysis_instruction(self, depth: str) -> str:
        """Get instruction based on analysis depth"""
        instructions = {
            "quick": "Provide a quick nutritional assessment focusing on the most important health aspects of this food item.",
            "standard": "Analyze this food item comprehensively, covering nutritional value, health benefits, potential concerns, and overall health rating.",
            "detailed": "Conduct an in-depth nutritional analysis of this food item, examining macronutrients, micronutrients, health implications, dietary fit, and providing detailed recommendations."
        }
        return instructions.get(depth, instructions["standard"])
    
    def _get_food_analysis_format(self, depth: str) -> List[str]:
        """Get output format based on analysis depth"""
        formats = {
            "quick": [
                "1. Health Score (0-100)",
                "2. Top 2-3 Benefits",
                "3. Main Consideration (if any)"
            ],
            "standard": [
                "1. Health Score (0-100) with brief justification",
                "2. Nutritional Highlights (3-4 key points)",
                "3. Health Benefits (2-3 points)",
                "4. Considerations/Warnings (if any)",
                "5. Best For (who should eat this)"
            ],
            "detailed": [
                "1. Comprehensive Nutritional Profile",
                "2. Health Score (0-100) with detailed justification",
                "3. Macronutrient Analysis",
                "4. Micronutrient Highlights",
                "5. Health Benefits (comprehensive)",
                "6. Potential Concerns (comprehensive)",
                "7. Dietary Fit Assessment",
                "8. Meal Timing Recommendations",
                "9. Portion Guidance",
                "10. Pairing Suggestions"
            ]
        }
        return formats.get(depth, formats["standard"])
    
    def _construct_prompt(self, config: Dict[str, Any]) -> str:
        """Construct the final prompt from configuration"""
        prompt_parts = []
        
        # Role
        if role := config.get("role"):
            prompt_parts.append(f"You are {role}.")
        
        # Instruction
        if instruction := config.get("instruction"):
            if isinstance(instruction, list):
                prompt_parts.append("Your task is as follows:")
                prompt_parts.extend(f"- {item}" for item in instruction)
            else:
                prompt_parts.append(f"Your task: {instruction}")
        
        # Context
        if context := config.get("context"):
            prompt_parts.append(f"\n{context}")
        
        # Output constraints
        if constraints := config.get("output_constraints"):
            prompt_parts.append("\n**Important Guidelines:**")
            prompt_parts.extend(f"- {constraint}" for constraint in constraints)
        
        # Style and tone
        if tone := config.get("style_or_tone"):
            prompt_parts.append("\n**Communication Style:**")
            prompt_parts.extend(f"- {guideline}" for guideline in tone)
        
        # Output format
        if format_ := config.get("output_format"):
            prompt_parts.append("\n**Structure your response as follows:**")
            if isinstance(format_, list):
                prompt_parts.extend(format_)
            else:
                prompt_parts.append(format_)
        
        # Goal
        if goal := config.get("goal"):
            prompt_parts.append(f"\n**Goal:** {goal}")
        
        # Final instruction
        prompt_parts.append("\nNow provide your analysis following the guidelines above.")
        
        return "\n".join(prompt_parts)


# Convenience function for quick usage
def create_health_advisor_prompt(
    prompt_type: PromptType,
    **kwargs
) -> str:
    """
    Quick function to create health advisor prompts
    
    Args:
        prompt_type: Type of prompt to create
        **kwargs: Arguments specific to the prompt type
        
    Returns:
        Formatted prompt string
    """
    builder = HealthAdvisorPromptBuilder()
    
    if prompt_type == PromptType.FOOD_ANALYSIS:
        return builder.build_food_analysis_prompt(**kwargs)
    elif prompt_type == PromptType.MEAL_PLAN:
        return builder.build_meal_plan_prompt(**kwargs)
    elif prompt_type == PromptType.DIET_CONSULTATION:
        return builder.build_diet_consultation_prompt(**kwargs)
    elif prompt_type == PromptType.NUTRITION_COMPARISON:
        return builder.build_nutrition_comparison_prompt(**kwargs)
    elif prompt_type == PromptType.RECIPE_SUGGESTION:
        return builder.build_recipe_suggestion_prompt(**kwargs)
    elif prompt_type == PromptType.ALLERGEN_CHECK:
        return builder.build_allergen_check_prompt(**kwargs)
    else:
        raise ValueError(f"Unknown prompt type: {prompt_type}")


# Testing/debugging helper
def preview_prompt(prompt: str, max_length: int = 800) -> None:
    """Print a preview of the generated prompt"""
    print("=" * 70)
    print("GENERATED HEALTH ADVISOR PROMPT")
    print("=" * 70)
    if len(prompt) > max_length:
        print(prompt[:max_length])
        print(f"\n... [Truncated - Full prompt is {len(prompt)} characters]")
    else:
        print(prompt)
    print("=" * 70)