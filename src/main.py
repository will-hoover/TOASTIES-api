from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from typing import Literal
import uvicorn

import services.toasties_service as toasties
import services.pantry_service as pantry
import services.admin_service as admin

from db.model import Scoresheet, Toast, Player
from utils.types import AdminRequest
from db.db import lifespan

app = FastAPI(lifespan=lifespan)

origins = [
    "https://butteredtoast-omega.vercel.app",
    "http://localhost:3000", 
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def check_auth(password: str, headers: dict[str, str]):
    if not await admin.is_authenticated(password):
        raise HTTPException(401, "Admin password is incorrect", headers=headers)

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/toast")
async def current_toast(response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    current = await toasties.get_live_toast()
    if current is None:
        raise HTTPException(404, "Buttered Toast is not live. Please start a Toast.", headers=response.headers)
    current = current.model_dump(by_alias=False)
    return current

@app.post("/start")
async def start_toast(toast_request: AdminRequest[Toast], response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    await check_auth(toast_request.password, response.headers)

    toast = toast_request.payload
    new_id = await toasties.start_toast(toast)
    if new_id == -1:
        raise HTTPException(409, "Cannot start a new toast while another is live", headers=response.headers)
    if new_id == -2:
        raise HTTPException(409, "That Toast already happened!", headers=response.headers)
    response.status_code = 201
    return { "number": toast.number, "id": str(new_id) }

@app.options("/start")
@app.options("/end")
@app.options("/scoresheet")
@app.options("/pantry/player")
@app.options("/pantry/pc_enable")
async def preflight():
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'POST, GET, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': '*'
    }
    return Response(status_code=204, headers=headers)

@app.post("/end")
async def finish_toast(request: AdminRequest[None], response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    await check_auth(request.password, response.headers)

    code = await toasties.end_toast()
    if code == -1:
        raise HTTPException(404, "Buttered Toast is not live", headers=response.headers)
    if code == 0:
        raise HTTPException(500, "Update failed", headers=response.headers)
    response.status_code = 204

@app.get("/rooms")
async def rooms(response: Response, toast: str | None = None):
    response.headers['Access-Control-Allow-Origin'] = "*"
    rooms = await toasties.get_rooms(toast)
    if rooms is None:
        raise HTTPException(404, "Toast des not exist", headers=response.headers)
    return {
        "rooms": rooms
    }

@app.post("/addroom")
async def addroom(response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    code = await toasties.add_room()
    if code == -1:
        raise HTTPException(409, "Buttered Toast is not live", headers=response.headers)
    if code == 0:
        raise HTTPException(404, "Toast does not exist", headers=response.headers)
    rooms = await toasties.get_rooms()
    return {
        "rooms": rooms
    }

@app.post("/scoresheet")
async def add_scoresheet(results: Scoresheet, response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    code = await toasties.add_scoresheet(results)
    if code == -1:
        raise HTTPException(409, "Specified Toast is not live", headers=response.headers)
    response.status_code = 201

@app.get("/stats/{room_number}")
async def room_stats(room_number: int, response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    stats = await toasties.get_stats(room=room_number)
    if stats == None:
        raise HTTPException(404, "Buttered Toast is not live", headers=response.headers)
    return stats

@app.get("/pantry/stats/{toast}")
@app.get("/stats")
async def combined_stats(response: Response, toast: str | None = None):
    response.headers['Access-Control-Allow-Origin'] = "*"
    stats = await toasties.get_stats(toast=toast)
    if stats == None:
        raise HTTPException(404, "Buttered Toast is not live", headers=response.headers)
    return stats

@app.get("/pantry/stats")
async def get_all_stats(content: Literal["Academic", "Trash"], response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    stats = await pantry.get_all_stats(content)
    return stats

@app.get("/roster/{room}")
async def get_last_roster(room: int, response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    roster = await toasties.get_last_roster(room)
    if roster is None:
        return []
    return roster

@app.post("/pantry/loadsheet")
async def load_sheet(ids: dict):
    # To be implemented
    pass

@app.post("/pantry/player")
async def add_player(player: Player, response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    if not await admin.can_add_players():
        return
    
    pid = await pantry.add_player(player)
    response.status_code = 201
    return {
        "id": pid
    }

@app.get("/pantry/players")
async def get_players(response: Response, since: int | None = None):
    response.headers['Access-Control-Allow-Origin'] = "*"
    players = await pantry.get_players(since)
    for i in range(len(players)):
        players[i] = players[i].model_dump(by_alias=False)

    return players

@app.get("/pantry/pc_enabled")
async def get_player_creation_allowed(response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    allowed = await admin.can_add_players()
    return { "allowed": allowed }

@app.post("/pantry/pc_enable")
async def toggle_player_creation_allowed(request: AdminRequest[None], response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    await check_auth(request.password, response.headers)

    new_value = await admin.toggle_add_players()
    return { "allowed": new_value}

@app.get("/pantry/toasts")
async def get_toasts(response: Response, content: Literal["Academic", "Trash"] | None = None):
    response.headers['Access-Control-Allow-Origin'] = "*"
    toasts = await pantry.get_toasts(content)
    return toasts

@app.get("/pantry/playerstats/{player}")
async def get_player_stats(player: str, response: Response):
    response.headers['Access-Control-Allow-Origin'] = "*"
    player_stats = await pantry.get_player_stats(player)
    return player_stats

if __name__ == "__main__":
    uvicorn.run("main:app", log_level="info", reload=True, host="localhost", port=8000)