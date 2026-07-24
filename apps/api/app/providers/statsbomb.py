from __future__ import annotations

from collections import Counter
from typing import Any

import httpx


class StatsBombOpenDataProvider:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def get(self, path: str) -> Any:
        with httpx.Client(base_url=self.base_url, timeout=30) as client:
            response = client.get(path)
            response.raise_for_status()
            return response.json()

    def competitions(self) -> list[dict[str, Any]]:
        rows = self.get("/competitions.json")
        return [
            {
                "competition_id": row.get("competition_id"),
                "season_id": row.get("season_id"),
                "competition_name": row.get("competition_name"),
                "season_name": row.get("season_name"),
                "country_name": row.get("country_name"),
                "match_updated": row.get("match_updated"),
            }
            for row in rows
        ]

    def matches(self, competition_id: int, season_id: int) -> list[dict[str, Any]]:
        return self.get(f"/matches/{competition_id}/{season_id}.json")

    def events(self, match_id: int) -> list[dict[str, Any]]:
        return self.get(f"/events/{match_id}.json")

    def lineups(self, match_id: int) -> list[dict[str, Any]]:
        return self.get(f"/lineups/{match_id}.json")

    def tactical_demo(self) -> dict[str, Any]:
        competitions = self.competitions()
        preferred = next((row for row in competitions if row.get("competition_name") in {"FIFA World Cup", "UEFA Euro"}), competitions[0])
        matches = self.matches(preferred["competition_id"], preferred["season_id"])
        match = matches[0]
        events = self.events(match["match_id"])
        shots = [event for event in events if event.get("type", {}).get("name") == "Shot"]
        passes = [event for event in events if event.get("type", {}).get("name") == "Pass"]
        pass_pairs = Counter(
            (event.get("player", {}).get("name", "Unknown"), event.get("pass", {}).get("recipient", {}).get("name", "Unknown"))
            for event in passes
            if event.get("pass", {}).get("recipient")
        )

        return {
            "source": "StatsBomb Open Data",
            "match": {
                "id": match.get("match_id"),
                "home": match.get("home_team", {}).get("home_team_name"),
                "away": match.get("away_team", {}).get("away_team_name"),
                "competition": preferred.get("competition_name"),
                "season": preferred.get("season_name"),
            },
            "formation": self._formation_from_events(events),
            "passing_network": [
                {"from": pair[0][0], "to": pair[0][1], "volume": pair[1]}
                for pair in pass_pairs.most_common(8)
            ],
            "shot_zones": self._shot_zones(shots),
        }

    def _formation_from_events(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        positions = []
        seen = set()
        for event in events:
            player = event.get("player", {}).get("name")
            location = event.get("location")
            if player and location and player not in seen:
                seen.add(player)
                positions.append({"name": player.split()[-1][:3].upper(), "x": round(location[0] / 120 * 100, 1), "y": round(location[1] / 80 * 100, 1)})
            if len(positions) >= 11:
                break
        return positions

    def _shot_zones(self, shots: list[dict[str, Any]]) -> list[dict[str, Any]]:
        zones = {"Left channel": [], "Central": [], "Right channel": [], "Box": []}
        for shot in shots:
            location = shot.get("location") or [0, 0]
            x, y = location[0], location[1]
            zone = "Central"
            if y < 26:
                zone = "Left channel"
            elif y > 54:
                zone = "Right channel"
            if x > 102:
                zone = "Box"
            zones[zone].append(shot.get("shot", {}).get("statsbomb_xg") or 0)
        return [{"zone": zone, "shots": len(values), "xg": round(sum(values), 2)} for zone, values in zones.items()]
