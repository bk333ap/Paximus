from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import os
from dotenv import load_dotenv
import httpx
from pathlib import Path

load_dotenv()

app = FastAPI(title="Pax-like Prototype")

# Serve frontend and data
frontend_path = Path(__file__).parent.parent / "frontend"
data_path = Path(__file__).parent.parent / "data"
app.mount("/static", StaticFiles(directory=frontend_path), name="static")
app.mount("/data", StaticFiles(directory=data_path), name="data")

# Simple in-memory game state (for 2 players)
game_state = {
    "status": "setup",  # setup | playing
    "players": {},  # player_id -> country
    "current_turn": None,
    "actions": {},  # player_id -> list of actions
    "date": "2026-01-01",
    "regions": {},  # region_id -> owner_country
    "history": [],
    "claimed": set()
}

# Placeholder - will load real region data later
# For prototype we use a small sample; full Natural Earth Admin-1 can be added

class ActionRequest(BaseModel):
    player_id: str
    actions: List[str]

class ClaimRequest(BaseModel):
    player_id: str
    country: str

@app.get("/")
async def root():
    return FileResponse(frontend_path / "index.html")

@app.get("/api/state")
async def get_state():
    return {
        "status": game_state["status"],
        "players": game_state["players"],
        "current_turn": game_state["current_turn"],
        "date": game_state["date"],
        "claimed": list(game_state["claimed"]),
        "history": game_state["history"][-5:]  # last 5 events
    }

@app.post("/api/claim")
async def claim_country(req: ClaimRequest):
    if game_state["status"] != "setup":
        raise HTTPException(400, "Game already started")
    if req.country in game_state["claimed"]:
        raise HTTPException(400, "Country already claimed")
    
    game_state["players"][req.player_id] = req.country
    game_state["claimed"].add(req.country)
    
    if len(game_state["players"]) == 2:
        game_state["status"] = "playing"
        # Set first turn to first player
        game_state["current_turn"] = list(game_state["players"].keys())[0]
    
    return {"success": True, "state": await get_state()}

@app.post("/api/action")
async def submit_action(req: ActionRequest):
    if game_state["status"] != "playing":
        raise HTTPException(400, "Game not in progress")
    if req.player_id != game_state["current_turn"]:
        raise HTTPException(400, "Not your turn")
    
    game_state["actions"][req.player_id] = req.actions
    return {"success": True}

@app.post("/api/end_turn")
async def end_turn(player_id: str):
    if game_state["current_turn"] != player_id:
        raise HTTPException(400, "Not your turn")
    
    players = list(game_state["players"].keys())
    current_idx = players.index(player_id)
    next_idx = (current_idx + 1) % 2
    
    if next_idx == 0:
        # Both have acted → ready for jump
        game_state["current_turn"] = "jump"
    else:
        game_state["current_turn"] = players[next_idx]
    
    return {"success": True, "next": game_state["current_turn"]}

@app.post("/api/jump")
async def jump_forward():
    if game_state["current_turn"] != "jump":
        raise HTTPException(400, "Both players must act first")
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        narrative = "No API key set. Add GOOGLE_API_KEY to .env. Prototype jump recorded."
    else:
        # Build prompt
        actions_text = "\n".join([
            f"{pid} ({game_state['players'].get(pid, '?')}): {', '.join(acts)}"
            for pid, acts in game_state["actions"].items()
        ])
        prompt = f"""Current date: {game_state['date']}
Players and their actions this round:
{actions_text}

Recent history: {game_state['history'][-3:] if game_state['history'] else 'None'}

Generate a narrative of events for the next period (1-3 months). 
Then list any region ownership changes in this exact JSON format at the end:
{{"narrative": "...", "region_changes": [{{"region": "Example Province", "from": "CountryA", "to": "CountryB"}}]}}

Keep it responsive to the players' choices. Do not invent random chaos."""

        # Call Gemini (using generateContent)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={api_key}"
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.7}
            }, timeout=60)
            if resp.status_code == 200:
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                narrative = text
            else:
                narrative = f"Gemini error: {resp.text}"
    
    game_state["history"].append({
        "date": game_state["date"],
        "narrative": narrative[:2000]  # truncate for storage
    })
    
    # Reset for next round
    game_state["actions"] = {}
    game_state["current_turn"] = list(game_state["players"].keys())[0]
    # Simple date advance (placeholder)
    game_state["date"] = "2026-04-01"  # TODO: proper advance
    
    return {"success": True, "narrative": narrative}

# TODO: Load region GeoJSON and country data
# TODO: Full Gemini integration with structured output for region transfers

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
