"""
FastAPI Backend for Clash Royale API Integration
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import httpx
import os
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

app = FastAPI(title="Clash Royale API Gateway", version="1.0.0")

# CORS middleware for Streamlit integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CLASH_API_BASE = "https://api.clashroyale.com/v1"
CLASH_KEY = os.getenv("CLASH_KEY")

if not CLASH_KEY:
    raise ValueError("CLASH_KEY not found in environment variables")

# Request/Response Models
class PlayerRequest(BaseModel):
    tag: str

class ClanRequest(BaseModel):
    tag: str

class ClanSearchRequest(BaseModel):
    name: Optional[str] = None
    location_id: Optional[int] = None
    min_members: Optional[int] = None
    max_members: Optional[int] = None
    min_score: Optional[int] = None
    limit: Optional[int] = 10

# HTTP Client with proper headers
async def get_clash_client():
    return httpx.AsyncClient(
        headers={
            "Authorization": f"Bearer {CLASH_KEY}",
            "Accept": "application/json"
        },
        timeout=30.0
    )

def encode_tag(tag: str) -> str:
    """Encode player/clan tag for URL (remove # and encode)"""
    tag = tag.strip().upper()
    if tag.startswith('#'):
        tag = tag[1:]
    return urllib.parse.quote(tag)

@app.get("/")
async def root():
    return {
        "message": "Clash Royale API Gateway",
        "status": "active",
        "endpoints": [
            "/player/{tag}",
            "/player/{tag}/upcomingchests",
            "/player/{tag}/battlelog",
            "/clan/{tag}",
            "/clan/{tag}/members",
            "/clans/search",
            "/cards",
            "/tournaments/{tag}",
            "/locations",
            "/challenges"
        ]
    }

@app.get("/player/{tag}")
async def get_player(tag: str):
    """Get player information by tag"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            encoded_tag = encode_tag(tag)
            response = await client.get(f"{CLASH_API_BASE}/players/%23{encoded_tag}")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/player/{tag}/upcomingchests")
async def get_upcoming_chests(tag: str):
    """Get player's upcoming chests"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            encoded_tag = encode_tag(tag)
            response = await client.get(
                f"{CLASH_API_BASE}/players/%23{encoded_tag}/upcomingchests"
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/player/{tag}/battlelog")
async def get_battle_log(tag: str):
    """Get player's recent battles"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            encoded_tag = encode_tag(tag)
            response = await client.get(
                f"{CLASH_API_BASE}/players/%23{encoded_tag}/battlelog"
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/clan/{tag}")
async def get_clan(tag: str):
    """Get clan information by tag"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            encoded_tag = encode_tag(tag)
            response = await client.get(f"{CLASH_API_BASE}/clans/%23{encoded_tag}")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/clan/{tag}/members")
async def get_clan_members(tag: str):
    """Get clan members list"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            encoded_tag = encode_tag(tag)
            response = await client.get(
                f"{CLASH_API_BASE}/clans/%23{encoded_tag}/members"
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/clans/search")
async def search_clans(
    name: Optional[str] = None,
    location_id: Optional[int] = None,
    min_members: Optional[int] = None,
    max_members: Optional[int] = None,
    min_score: Optional[int] = None,
    limit: int = 10
):
    """Search for clans with filters"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            params = {"limit": limit}
            if name:
                params["name"] = name
            if location_id:
                params["locationId"] = location_id
            if min_members:
                params["minMembers"] = min_members
            if max_members:
                params["maxMembers"] = max_members
            if min_score:
                params["minScore"] = min_score
            
            response = await client.get(f"{CLASH_API_BASE}/clans", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/cards")
async def get_cards():
    """Get list of all available cards"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            response = await client.get(f"{CLASH_API_BASE}/cards")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/locations")
async def get_locations(limit: int = 100):
    """Get list of available locations"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            response = await client.get(
                f"{CLASH_API_BASE}/locations",
                params={"limit": limit}
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/challenges")
async def get_challenges():
    """Get list of current global tournaments"""
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {CLASH_KEY}"},
        timeout=30.0
    ) as client:
        try:
            response = await client.get(f"{CLASH_API_BASE}/challenges")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "clash-royale-api-gateway"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)