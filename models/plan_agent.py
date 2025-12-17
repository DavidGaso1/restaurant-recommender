import os
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from utils.data_loader import DataLoader
from models_db import HealthGoal
from datetime import datetime

# Define State
class PlanAgentState(TypedDict):
    messages: Annotated[List[BaseMessage], "The conversation messages"]
    user_id: str
    user_profile: Optional[Dict[str, Any]]

# Define Tools
@tool
def get_current_plan(user_id: str) -> str:
    """Fetch the user's current health goal and plan details."""
    loader = DataLoader()
    # In a real app, we would query the DB. For now, we'll simulate or fetch if possible.
    # Since we don't have a direct DB session here easily without dependency injection, 
    # we will mock the read for the purpose of this agent or use the loader if it supports it.
    
    # Mocking for now as DataLoader doesn't have specific HealthGoal methods exposed yet
    # In a real implementation, we would add get_health_goal to DataLoader
    return f"Current plan for user {user_id}: High Protein & Low Carb. Daily Goal: 2000 kcal."

@tool
def update_user_plan(user_id: str, plan_type: str, daily_calories: int) -> str:
    """
    Update the user's health plan.
    
    Args:
        user_id: The ID of the user.
        plan_type: The type of plan (e.g., 'Weight Loss', 'Muscle Gain', 'Keto', 'Vegan').
        daily_calories: The daily calorie target.
    """
    # Here we would update the database
    # For prototype, we'll just return a success message
    return f"Successfully updated plan to {plan_type} with {daily_calories} daily calories."

class PlanAgent:
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found")
            
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0,
            google_api_key=self.gemini_api_key
        )
        
        self.tools = [get_current_plan, update_user_plan]
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        # Build Graph
        builder = StateGraph(PlanAgentState)
        builder.add_node("agent", self.call_model)
        builder.add_node("tools", ToolNode(self.tools))
        
        builder.set_entry_point("agent")
        builder.add_conditional_edges("agent", self.should_continue)
        builder.add_edge("tools", "agent")
        
        self.graph = builder.compile()

    def call_model(self, state: PlanAgentState):
        messages = state['messages']
        # Add system prompt if it's the first message or ensure context
        if not isinstance(messages[0], SystemMessage):
             system_prompt = SystemMessage(content="""
                You are an expert Diet Plan Manager AI. 
                Your role is to help users view and update their dietary plans.
                You have access to tools to get the current plan and update it.
                
                If a user asks to change their plan, ALWAYS ask for confirmation and specific details (e.g., which plan type, calorie goal) if not provided.
                Supported plan types: Weight Loss, Muscle Gain, Maintenance, Keto, Vegan, Paleo.
                
                Be helpful, concise, and professional.
            """)
             messages = [system_prompt] + messages
             
        response = self.llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(self, state: PlanAgentState):
        messages = state['messages']
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return END

    async def process_message(self, user_id: str, message: str, history: List[BaseMessage] = []) -> str:
        """Process a user message through the agent"""
        inputs = {
            "messages": history + [HumanMessage(content=message)],
            "user_id": user_id,
            "user_profile": {} # Could fetch profile
        }
        
        final_state = await self.graph.ainvoke(inputs)
        return final_state['messages'][-1].content
