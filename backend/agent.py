"""
LangChain Agent for Clash Royale Assistant
"""
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import StructuredTool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

FASTAPI_BASE_URL = os.getenv("FASTAPI_BASE_URL", "http://localhost:8000")

# Tool Input Schemas
class PlayerInput(BaseModel):
    tag: str = Field(description="Player tag (with or without #)")

class ClanInput(BaseModel):
    tag: str = Field(description="Clan tag (with or without #)")

class ClanSearchInput(BaseModel):
    name: Optional[str] = Field(None, description="Clan name to search for")
    min_members: Optional[int] = Field(None, description="Minimum members")
    min_score: Optional[int] = Field(None, description="Minimum clan score")
    limit: int = Field(10, description="Number of results to return")

# Tool Functions
async def get_player_info(tag: str) -> Dict[str, Any]:
    """Get detailed information about a player including trophies, level, cards, and stats"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/player/{tag}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_player_battles(tag: str) -> Dict[str, Any]:
    """Get recent battle history for a player"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/player/{tag}/battlelog")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_player_chests(tag: str) -> Dict[str, Any]:
    """Get upcoming chests for a player"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/player/{tag}/upcomingchests")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_clan_info(tag: str) -> Dict[str, Any]:
    """Get detailed information about a clan including members, description, and stats"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/clan/{tag}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_clan_members(tag: str) -> Dict[str, Any]:
    """Get list of all members in a clan"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/clan/{tag}/members")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def search_clans(
    name: Optional[str] = None,
    min_members: Optional[int] = None,
    min_score: Optional[int] = None,
    limit: int = 10
) -> Dict[str, Any]:
    """Search for clans by name or filters"""
    async with httpx.AsyncClient() as client:
        try:
            params = {"limit": limit}
            if name:
                params["name"] = name
            if min_members:
                params["min_members"] = min_members
            if min_score:
                params["min_score"] = min_score
            
            response = await client.get(f"{FASTAPI_BASE_URL}/clans/search", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_all_cards() -> Dict[str, Any]:
    """Get information about all cards in Clash Royale"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/cards")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

async def get_challenges() -> Dict[str, Any]:
    """Get information about current global tournaments and challenges"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{FASTAPI_BASE_URL}/challenges")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

# Create LangChain Tools
tools = [
    StructuredTool.from_function(
        coroutine=get_player_info,
        name="get_player_info",
        description="Get detailed player information including name, trophies, level, clan, and card collection. Use this when user asks about a player's profile, stats, or general information.",
        args_schema=PlayerInput
    ),
    StructuredTool.from_function(
        coroutine=get_player_battles,
        name="get_player_battles",
        description="Get player's recent battle history. Use this when user asks about recent matches, wins/losses, or battle performance.",
        args_schema=PlayerInput
    ),
    StructuredTool.from_function(
        coroutine=get_player_chests,
        name="get_player_chests",
        description="Get upcoming chests for a player. Use this when user asks about chest cycle or upcoming rewards.",
        args_schema=PlayerInput
    ),
    StructuredTool.from_function(
        coroutine=get_clan_info,
        name="get_clan_info",
        description="Get clan information including name, description, members, score, and requirements. Use this for general clan queries.",
        args_schema=ClanInput
    ),
    StructuredTool.from_function(
        coroutine=get_clan_members,
        name="get_clan_members",
        description="Get detailed list of all members in a clan. Use when user asks about clan roster or specific members.",
        args_schema=ClanInput
    ),
    StructuredTool.from_function(
        coroutine=search_clans,
        name="search_clans",
        description="Search for clans by name or filters. Use when user wants to find clans to join or compare clans.",
        args_schema=ClanSearchInput
    ),
    StructuredTool.from_function(
        coroutine=get_all_cards,
        name="get_all_cards",
        description="Get information about all cards in Clash Royale. Use when user asks about card stats, comparisons, or general card information.",
    ),
    StructuredTool.from_function(
        coroutine=get_challenges,
        name="get_challenges",
        description="Get current global tournaments and challenges. Use when user asks about ongoing events or tournaments.",
    ),
]

# System Prompt
SYSTEM_PROMPT = """You are a helpful Clash Royale assistant. You have access to the Clash Royale API and can help users with:

- Player statistics and profiles
- Battle history and performance
- Upcoming chest cycles
- Clan information and member lists
- Clan searching
- Card information and stats
- Current tournaments and challenges

When users provide player or clan tags, they might include or omit the '#' symbol - both are valid.

Important guidelines:
- Be conversational and friendly
- Provide clear, structured information
- When showing stats, highlight the most important metrics
- If an error occurs (like invalid tag), explain it clearly and guide the user
- For battle results, summarize key insights like win rates or recent performance
- When comparing stats, provide context and analysis

Always cite the data source as "Clash Royale API" when presenting information."""

# Create the prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

class ClashRoyaleAgent:
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.7):
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            streaming=True
        )
        
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=tools,
            prompt=prompt
        )
        
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5
        )
    
    async def astream(self, query: str, chat_history: List = None):
        """Stream agent responses"""
        if chat_history is None:
            chat_history = []
        
        async for chunk in self.agent_executor.astream({
            "input": query,
            "chat_history": chat_history
        }):
            yield chunk
    
    async def ainvoke(self, query: str, chat_history: List = None):
        """Non-streaming invocation"""
        if chat_history is None:
            chat_history = []
        
        result = await self.agent_executor.ainvoke({
            "input": query,
            "chat_history": chat_history
        })
        return result

# Factory function
def create_agent(model_name: str = "gpt-4o-mini", temperature: float = 0.7) -> ClashRoyaleAgent:
    """Create and return a ClashRoyaleAgent instance"""
    return ClashRoyaleAgent(model_name=model_name, temperature=temperature)