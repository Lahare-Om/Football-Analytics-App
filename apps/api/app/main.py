import asyncio
from random import choice

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.providers.api_football import ApiFootballProvider
from app.providers.football_data import FootballDataProvider
from app.providers.statsbomb import StatsBombOpenDataProvider
from app.seed import club_directory, competitions, fantasy, live_matches, news, player_directory, predictions, standings, tactical
from app.settings import get_settings

settings = get_settings()
provider = ApiFootballProvider(settings.api_football_key, settings.api_football_base_url, settings.football_season)
backup_provider = FootballDataProvider(settings.football_data_key, settings.football_data_base_url)
statsbomb_provider = StatsBombOpenDataProvider(settings.statsbomb_base_url)
app = FastAPI(title="Football Intelligence API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "football-intelligence-api"}


@app.get("/data/status")
def data_status():
    return {
        "mode": "live-provider" if provider.enabled else "backup-provider" if backup_provider.enabled else "sample-fallback",
        "provider": "api-football" if provider.enabled else "football-data.org" if backup_provider.enabled else "seed-data",
        "backup_provider": "football-data.org" if backup_provider.enabled else None,
        "analytics_provider": "statsbomb-open-data",
        "sportmonks_configured": bool(settings.sportmonks_token),
        "season": settings.football_season,
        "message": "Using API-Football live data" if provider.enabled else "Using football-data.org backup" if backup_provider.enabled else "Set API_FOOTBALL_KEY to enable real-time data",
    }


@app.get("/matches/live")
def get_live_matches():
    if provider.enabled:
        matches = safe_call(provider.live_matches, [])
        if matches:
            return matches
    if backup_provider.enabled:
        matches = safe_call(backup_provider.matches, [])
        if matches:
            return matches
    return live_matches


@app.get("/matches/{match_id}")
def get_match(match_id: str):
    source = safe_call(provider.live_matches, []) if provider.enabled else live_matches
    match = next((match for match in source if str(match.get("id") if isinstance(match, dict) else match.id) == match_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@app.get("/standings")
def get_standings():
    if provider.enabled:
        live_standings = safe_call(provider.standings, [])
        if live_standings:
            return live_standings
    if backup_provider.enabled:
        backup_standings = safe_call(backup_provider.standings, [])
        if backup_standings:
            return backup_standings
    return standings


@app.get("/competitions")
def get_competitions():
    if provider.enabled:
        live_competitions = safe_call(provider.competitions, [])
        if live_competitions:
            return live_competitions
    if backup_provider.enabled:
        backup_competitions = safe_call(backup_provider.competitions, [])
        if backup_competitions:
            return backup_competitions
    return competitions


@app.get("/competitions/{competition_id}")
def get_competition(competition_id: str):
    source = safe_call(provider.competitions, []) if provider.enabled else competitions
    if not source and backup_provider.enabled:
        source = safe_call(backup_provider.competitions, [])
    competition = next((item for item in source if item["id"] == competition_id), None)
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")
    return competition


@app.get("/clubs")
def get_clubs():
    live_clubs = []
    if provider.enabled:
        live_clubs = safe_call(provider.clubs, [])
        if len(live_clubs) >= 20:
            return live_clubs
    if backup_provider.enabled:
        backup_clubs = safe_call(backup_provider.clubs, [])
        if backup_clubs:
            return backup_clubs
    return live_clubs or club_directory


@app.get("/clubs/{club_id}")
def get_club(club_id: str):
    club = next((club for club in club_directory if club["id"] == club_id), None)
    if club is None:
        raise HTTPException(status_code=404, detail="Club not found")
    return club


@app.get("/players")
def get_players():
    live_players = []
    if provider.enabled:
        live_players = safe_call(provider.players, [])
        if len(live_players) >= 100:
            return live_players
    if backup_provider.enabled:
        backup_players = safe_call(backup_provider.players, [])
        if backup_players:
            return backup_players
    return live_players or player_directory


@app.get("/players/{player_id}")
def get_player(player_id: str):
    player = next((player for player in player_directory if player["id"] == player_id), None)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@app.get("/predictions")
def get_predictions():
    return predictions


@app.get("/news")
def get_news():
    return news


@app.get("/fantasy")
def get_fantasy():
    return fantasy


@app.get("/tactical")
def get_tactical():
    live_tactical = safe_call(statsbomb_provider.tactical_demo, None)
    return live_tactical or tactical


@app.get("/statsbomb/competitions")
def get_statsbomb_competitions():
    return safe_call(statsbomb_provider.competitions, [])


@app.get("/statsbomb/matches/{competition_id}/{season_id}")
def get_statsbomb_matches(competition_id: int, season_id: int):
    return safe_call(lambda: statsbomb_provider.matches(competition_id, season_id), [])


@app.get("/statsbomb/events/{match_id}")
def get_statsbomb_events(match_id: int):
    return safe_call(lambda: statsbomb_provider.events(match_id), [])


@app.get("/search")
def search(q: str = ""):
    query = q.lower().strip()
    if not query:
        return {"clubs": club_directory, "players": player_directory, "competitions": competitions}
    return {
        "clubs": [club for club in club_directory if query in club["name"].lower() or query in club["league"].lower()],
        "players": [player for player in player_directory if query in player["name"].lower() or query in player["club"].lower()],
        "competitions": [competition for competition in competitions if query in competition["name"].lower()],
    }


def safe_call(fn, fallback):
    try:
        return fn()
    except Exception:
        return fallback


@app.websocket("/ws/live")
async def live_feed(websocket: WebSocket):
    await websocket.accept()
    current_minute = live_matches[0].minute
    phrases = ["Sustained pressure", "Counter attack", "High regain", "Shot blocked", "VAR check cleared"]

    try:
        while True:
            await asyncio.sleep(3)
            current_minute = min(current_minute + 1, 90)
            payload = live_matches[0].model_dump()
            payload["minute"] = current_minute
            payload["pulse"] = {
                "label": choice(phrases),
                "intensity": choice([62, 71, 78, 84, 89]),
            }
            await websocket.send_json(payload)
    except WebSocketDisconnect:
        return
