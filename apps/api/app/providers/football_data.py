from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import httpx


COMPETITIONS = ["PL", "PD", "BL1", "SA", "FL1", "CL"]


class FootballDataProvider:
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._cache: dict[str, Any] = {}

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not self.enabled:
            return {}
        cache_key = f"{path}:{params or {}}"
        if cache_key in self._cache:
            return self._cache[cache_key]
        with httpx.Client(base_url=self.base_url, timeout=20) as client:
            response = client.get(path, params=params, headers={"X-Auth-Token": self.api_key})
            response.raise_for_status()
            payload = response.json()
            self._cache[cache_key] = payload
            return payload

    def matches(self) -> list[dict[str, Any]]:
        today = date.today()
        payload = self.get("/matches", {"dateFrom": today.isoformat(), "dateTo": (today + timedelta(days=7)).isoformat()})
        return [self._match(row) for row in payload.get("matches", [])]

    def competitions(self) -> list[dict[str, Any]]:
        payload = self.get("/competitions")
        rows = [item for item in payload.get("competitions", []) if item.get("code") in COMPETITIONS]
        return [
            {
                "id": row.get("code", "").lower(),
                "provider_id": row.get("id"),
                "name": row.get("name"),
                "country": row.get("area", {}).get("name"),
                "season": str(row.get("currentSeason", {}).get("startDate", ""))[:4],
                "clubs": 0,
                "fixtures": 0,
                "leaders": {"top_scorer": "football-data.org", "top_assists": "football-data.org", "clean_sheets": "football-data.org"},
                "standings": self.standings(row.get("code")),
            }
            for row in rows
        ]

    def clubs(self) -> list[dict[str, Any]]:
        clubs = []
        for code in COMPETITIONS:
            payload = self.get(f"/competitions/{code}/teams")
            competition = payload.get("competition", {}).get("name") or code
            for item in payload.get("teams", []):
                clubs.append(self._club(item, competition))
        return clubs

    def players(self) -> list[dict[str, Any]]:
        players = []
        for club in self.clubs():
            for player in club.get("squad", []):
                players.append(
                    {
                        "id": player.get("id"),
                        "provider_id": player.get("id"),
                        "name": player.get("name"),
                        "club": club.get("name"),
                        "role": player.get("role") or "Player",
                        "market_value": "football-data.org",
                        "stats": {"goals": 0, "assists": 0, "xg": 0, "xa": 0, "dribbles": 0, "pass_accuracy": 0},
                        "trend": [],
                    }
                )
        return players

    def standings(self, code: str = "PL") -> list[dict[str, Any]]:
        payload = self.get(f"/competitions/{code}/standings")
        tables = payload.get("standings", [])
        table = next((item for item in tables if item.get("type") == "TOTAL"), tables[0] if tables else {})
        return [
            {
                "rank": row.get("position"),
                "club": row.get("team", {}).get("name"),
                "played": row.get("playedGames", 0),
                "wins": row.get("won", 0),
                "draws": row.get("draw", 0),
                "losses": row.get("lost", 0),
                "goal_difference": row.get("goalDifference", 0),
                "points": row.get("points", 0),
                "form": [],
            }
            for row in table.get("table", [])
        ]

    def _match(self, row: dict[str, Any]) -> dict[str, Any]:
        home = row.get("homeTeam", {})
        away = row.get("awayTeam", {})
        score = row.get("score", {}).get("fullTime", {})
        return {
            "id": str(row.get("id")),
            "provider_id": row.get("id"),
            "league": row.get("competition", {}).get("name"),
            "status": row.get("status"),
            "minute": 0,
            "home": self._team(home),
            "away": self._team(away),
            "home_score": score.get("home") or 0,
            "away_score": score.get("away") or 0,
            "venue": "football-data.org",
            "stats": {"possession_home": 0, "possession_away": 0, "shots_home": 0, "shots_away": 0, "xg_home": 0, "xg_away": 0, "pass_accuracy_home": 0, "pass_accuracy_away": 0, "corners_home": 0, "corners_away": 0, "fouls_home": 0, "fouls_away": 0},
            "timeline": [],
        }

    def _team(self, row: dict[str, Any]) -> dict[str, Any]:
        name = row.get("name") or "Team"
        return {"id": str(row.get("id")), "provider_id": row.get("id"), "name": name, "short_name": row.get("tla") or name[:3].upper(), "logo": row.get("crest") or name[:1], "color": "#38d5ff"}

    def _club(self, row: dict[str, Any], competition: str) -> dict[str, Any]:
        return {
            "id": str(row.get("id")),
            "provider_id": row.get("id"),
            "name": row.get("name"),
            "league": competition,
            "country": row.get("area", {}).get("name"),
            "stadium": row.get("venue") or "Unknown",
            "manager": row.get("coach", {}).get("name") if isinstance(row.get("coach"), dict) else "football-data.org",
            "founded": row.get("founded") or "-",
            "position": "-",
            "rating": 0,
            "logo": row.get("crest"),
            "form": [],
            "metrics": {"attack": 0, "midfield": 0, "defence": 0, "press": 0, "xg": 0, "xga": 0},
            "squad": [
                {
                    "id": str(player.get("id")),
                    "name": player.get("name"),
                    "role": player.get("position") or "Player",
                    "age": "-",
                    "rating": "-",
                    "value": "football-data.org",
                }
                for player in row.get("squad", [])
            ],
            "fixtures": [],
        }
