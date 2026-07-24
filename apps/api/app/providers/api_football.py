from __future__ import annotations

from typing import Any

import httpx


LEAGUES = [
    {"id": 39, "slug": "premier-league", "name": "Premier League", "country": "England"},
    {"id": 140, "slug": "laliga", "name": "La Liga", "country": "Spain"},
    {"id": 78, "slug": "bundesliga", "name": "Bundesliga", "country": "Germany"},
    {"id": 135, "slug": "serie-a", "name": "Serie A", "country": "Italy"},
    {"id": 61, "slug": "ligue-1", "name": "Ligue 1", "country": "France"},
    {"id": 2, "slug": "champions-league", "name": "Champions League", "country": "Europe"},
]


class ApiFootballProvider:
    def __init__(self, api_key: str, base_url: str, season: int):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.season = season
        self._cache: dict[str, dict[str, Any]] = {}

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    @property
    def season_candidates(self) -> list[int]:
        return [self.season, self.season - 1, self.season + 1]

    def get_payload(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not self.enabled:
            return {"response": []}
        cache_key = f"{path}:{params or {}}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        with httpx.Client(base_url=self.base_url, timeout=20) as client:
            response = client.get(path, params=params, headers={"x-apisports-key": self.api_key})
            response.raise_for_status()
            payload = response.json()
            self._cache[cache_key] = payload
            return payload

    def get(self, path: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        return self.get_payload(path, params).get("response", [])

    def live_matches(self) -> list[dict[str, Any]]:
        fixtures = self.get("/fixtures", {"live": "all"})
        return [self._fixture_to_match(item) for item in fixtures]

    def competitions(self) -> list[dict[str, Any]]:
        return [
            {
                "id": league["slug"],
                "provider_id": league["id"],
                "name": league["name"],
                "country": league["country"],
                "season": str(self.season),
                "clubs": 0,
                "fixtures": 0,
                "leaders": {"top_scorer": "Provider data", "top_assists": "Provider data", "clean_sheets": "Provider data"},
                "standings": self.standings(league["id"]),
            }
            for league in LEAGUES
        ]

    def standings(self, league_id: int = 39) -> list[dict[str, Any]]:
        rows = []
        for season in self.season_candidates:
            rows = self.get("/standings", {"league": league_id, "season": season})
            if rows:
                break
        table = rows[0].get("league", {}).get("standings", [[]]) if rows else [[]]
        return [
            {
                "rank": row.get("rank"),
                "club": row.get("team", {}).get("name"),
                "played": row.get("all", {}).get("played", 0),
                "wins": row.get("all", {}).get("win", 0),
                "draws": row.get("all", {}).get("draw", 0),
                "losses": row.get("all", {}).get("lose", 0),
                "goal_difference": row.get("goalsDiff", 0),
                "points": row.get("points", 0),
                "form": list(row.get("form") or "")[-5:],
            }
            for row in table[0]
        ]

    def clubs(self, league_id: int | None = None) -> list[dict[str, Any]]:
        league_ids = [league_id] if league_id else [league["id"] for league in LEAGUES]
        teams = []
        for item in league_ids:
            for season in self.season_candidates:
                rows = self.get("/teams", {"league": item, "season": season})
                if rows:
                    teams.extend(rows)
                    break
        return [
            {
                "id": str(item.get("team", {}).get("id")),
                "provider_id": item.get("team", {}).get("id"),
                "name": item.get("team", {}).get("name"),
                "league": "API-Football",
                "country": item.get("team", {}).get("country"),
                "stadium": item.get("venue", {}).get("name") or "Unknown",
                "manager": "Provider feed",
                "founded": item.get("team", {}).get("founded") or "-",
                "position": "-",
                "rating": 0,
                "logo": item.get("team", {}).get("logo"),
                "form": [],
                "metrics": {"attack": 0, "midfield": 0, "defence": 0, "press": 0, "xg": 0, "xga": 0},
                "squad": [],
                "fixtures": [],
            }
            for item in teams
        ]

    def players(self, league_id: int | None = None) -> list[dict[str, Any]]:
        league_ids = [league_id] if league_id else [league["id"] for league in LEAGUES]
        rows = []
        for item in league_ids:
            first_page = {"response": [], "paging": {"total": 1}}
            season_used = self.season
            for season in self.season_candidates:
                first_page = self.get_payload("/players", {"league": item, "season": season, "page": 1})
                if first_page.get("response"):
                    season_used = season
                    break
            rows.extend(first_page.get("response", []))
        return [self._player_to_profile(item) for item in rows]

    def fixture_statistics(self, fixture_id: int) -> list[dict[str, Any]]:
        return self.get("/fixtures/statistics", {"fixture": fixture_id})

    def fixture_events(self, fixture_id: int) -> list[dict[str, Any]]:
        return self.get("/fixtures/events", {"fixture": fixture_id})

    def fixture_players(self, fixture_id: int) -> list[dict[str, Any]]:
        return self.get("/fixtures/players", {"fixture": fixture_id})

    def _fixture_to_match(self, item: dict[str, Any]) -> dict[str, Any]:
        fixture = item.get("fixture", {})
        league = item.get("league", {})
        teams = item.get("teams", {})
        goals = item.get("goals", {})
        status = fixture.get("status", {})
        fixture_id = fixture.get("id")
        stats = self._stats_from_fixture(item)
        events = self.fixture_events(fixture_id) if fixture_id else []

        return {
            "id": str(fixture_id),
            "provider_id": fixture_id,
            "league": league.get("name"),
            "status": status.get("short") or status.get("long"),
            "minute": status.get("elapsed") or 0,
            "home": self._team_summary(teams.get("home", {})),
            "away": self._team_summary(teams.get("away", {})),
            "home_score": goals.get("home") or 0,
            "away_score": goals.get("away") or 0,
            "venue": fixture.get("venue", {}).get("name") or "Unknown venue",
            "stats": stats,
            "timeline": [self._event_to_timeline(event) for event in events],
        }

    def _stats_from_fixture(self, item: dict[str, Any]) -> dict[str, Any]:
        teams = item.get("teams", {})
        fixture_stats = item.get("statistics") or []
        if not fixture_stats and item.get("fixture", {}).get("id"):
            fixture_stats = self.fixture_statistics(item["fixture"]["id"])

        def team_stats(team_name: str) -> dict[str, Any]:
            for row in fixture_stats:
                if row.get("team", {}).get("name") == team_name:
                    return {stat.get("type"): stat.get("value") for stat in row.get("statistics", [])}
            return {}

        home_stats = team_stats(teams.get("home", {}).get("name"))
        away_stats = team_stats(teams.get("away", {}).get("name"))

        return {
            "possession_home": self._percent(home_stats.get("Ball Possession")),
            "possession_away": self._percent(away_stats.get("Ball Possession")),
            "shots_home": home_stats.get("Total Shots") or 0,
            "shots_away": away_stats.get("Total Shots") or 0,
            "xg_home": home_stats.get("expected_goals") or 0,
            "xg_away": away_stats.get("expected_goals") or 0,
            "pass_accuracy_home": self._percent(home_stats.get("Passes %")),
            "pass_accuracy_away": self._percent(away_stats.get("Passes %")),
            "corners_home": home_stats.get("Corner Kicks") or 0,
            "corners_away": away_stats.get("Corner Kicks") or 0,
            "fouls_home": home_stats.get("Fouls") or 0,
            "fouls_away": away_stats.get("Fouls") or 0,
        }

    def _team_summary(self, team: dict[str, Any]) -> dict[str, Any]:
        name = team.get("name") or "Team"
        return {
            "id": str(team.get("id")),
            "provider_id": team.get("id"),
            "name": name,
            "short_name": "".join(word[0] for word in name.split()[:3]).upper(),
            "logo": team.get("logo") or name[:1],
            "color": "#35f48b",
        }

    def _event_to_timeline(self, event: dict[str, Any]) -> dict[str, Any]:
        return {
            "minute": event.get("time", {}).get("elapsed") or 0,
            "team": event.get("team", {}).get("name") or "",
            "type": (event.get("type") or "").lower(),
            "label": event.get("detail") or event.get("type") or "Event",
            "player": event.get("player", {}).get("name") or "",
        }

    def _player_to_profile(self, item: dict[str, Any]) -> dict[str, Any]:
        player = item.get("player", {})
        stats = (item.get("statistics") or [{}])[0]
        team = stats.get("team", {})
        games = stats.get("games", {})
        goals = stats.get("goals", {})
        passes = stats.get("passes", {})
        dribbles = stats.get("dribbles", {})
        return {
            "id": str(player.get("id")),
            "provider_id": player.get("id"),
            "name": player.get("name"),
            "club": team.get("name") or "Unknown",
            "role": games.get("position") or "Player",
            "market_value": "Provider feed",
            "photo": player.get("photo"),
            "stats": {
                "goals": goals.get("total") or 0,
                "assists": goals.get("assists") or 0,
                "xg": 0,
                "xa": 0,
                "dribbles": dribbles.get("success") or 0,
                "pass_accuracy": passes.get("accuracy") or 0,
            },
            "trend": [],
        }

    def _percent(self, value: Any) -> int:
        if isinstance(value, str):
            return int(value.replace("%", "") or 0)
        return int(value or 0)
