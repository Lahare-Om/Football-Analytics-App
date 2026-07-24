from app.models import ClubProfile, LiveMatch, MatchEvent, MatchStats, PlayerProfile, Prediction, StandingRow, TeamSummary


arsenal = TeamSummary(id="ars", name="Arsenal", short_name="ARS", logo="A", color="#ef4444")
city = TeamSummary(id="mci", name="Manchester City", short_name="MCI", logo="M", color="#38bdf8")
real = TeamSummary(id="rma", name="Real Madrid", short_name="RMA", logo="R", color="#f8fafc")
bayern = TeamSummary(id="bay", name="Bayern Munich", short_name="BAY", logo="B", color="#dc2626")

live_matches = [
    LiveMatch(
        id="match-001",
        league="Premier League",
        status="LIVE",
        minute=76,
        home=arsenal,
        away=city,
        home_score=2,
        away_score=1,
        venue="Emirates Stadium",
        stats=MatchStats(possession_home=48, possession_away=52, shots_home=13, shots_away=11, xg_home=1.84, xg_away=1.27, pass_accuracy_home=87, pass_accuracy_away=90, corners_home=5, corners_away=4, fouls_home=9, fouls_away=12),
        timeline=[
            MatchEvent(minute=9, team="ARS", type="goal", label="Goal", player="Bukayo Saka"),
            MatchEvent(minute=33, team="MCI", type="goal", label="Goal", player="Phil Foden"),
            MatchEvent(minute=52, team="MCI", type="card", label="Yellow card", player="Rodri"),
            MatchEvent(minute=68, team="ARS", type="goal", label="Goal", player="Martin Odegaard"),
            MatchEvent(minute=73, team="ARS", type="sub", label="Substitution", player="Gabriel Jesus"),
        ],
    ),
    LiveMatch(
        id="match-002",
        league="Champions League",
        status="HT",
        minute=45,
        home=real,
        away=bayern,
        home_score=1,
        away_score=1,
        venue="Santiago Bernabeu",
        stats=MatchStats(possession_home=55, possession_away=45, shots_home=8, shots_away=6, xg_home=0.96, xg_away=0.72, pass_accuracy_home=91, pass_accuracy_away=84, corners_home=3, corners_away=2, fouls_home=5, fouls_away=8),
        timeline=[
            MatchEvent(minute=18, team="RMA", type="goal", label="Goal", player="Vinicius Junior"),
            MatchEvent(minute=39, team="BAY", type="goal", label="Goal", player="Jamal Musiala"),
        ],
    ),
]

standings = [
    StandingRow(rank=1, club="Arsenal", played=31, wins=22, draws=6, losses=3, goal_difference=41, points=72, form=["W", "W", "D", "W", "W"]),
    StandingRow(rank=2, club="Manchester City", played=31, wins=21, draws=7, losses=3, goal_difference=39, points=70, form=["W", "D", "W", "W", "L"]),
    StandingRow(rank=3, club="Liverpool", played=31, wins=20, draws=8, losses=3, goal_difference=34, points=68, form=["D", "W", "W", "D", "W"]),
    StandingRow(rank=4, club="Tottenham", played=31, wins=18, draws=5, losses=8, goal_difference=18, points=59, form=["L", "W", "W", "D", "W"]),
]

clubs = [
    ClubProfile(
        id="ars",
        name="Arsenal",
        league="Premier League",
        position=1,
        form=["W", "W", "D", "W", "W"],
        metrics={"win_rate": 71, "goals_per_game": 2.3, "clean_sheets": 14, "possession": 59, "passing_accuracy": 88},
        top_players=[
            {"name": "Bukayo Saka", "role": "RW", "rating": 8.1, "goals": 15},
            {"name": "Martin Odegaard", "role": "AM", "rating": 7.9, "assists": 11},
            {"name": "William Saliba", "role": "CB", "rating": 7.6, "duels_won": 68},
        ],
    )
]

players = [
    PlayerProfile(
        id="saka",
        name="Bukayo Saka",
        club="Arsenal",
        role="Right winger",
        market_value="EUR 120M",
        stats={"goals": 15, "assists": 10, "xg": 13.8, "xa": 8.4, "dribbles": 62, "pass_accuracy": 84},
        trend=[
            {"month": "Aug", "g+a": 3, "xg": 2.4},
            {"month": "Sep", "g+a": 5, "xg": 3.6},
            {"month": "Oct", "g+a": 4, "xg": 3.1},
            {"month": "Nov", "g+a": 7, "xg": 4.5},
            {"month": "Dec", "g+a": 6, "xg": 4.2},
        ],
    )
]

predictions = [
    Prediction(match_id="match-001", headline="Arsenal edge projected by pressure quality", home_win=47, draw=26, away_win=27, projected_score="2-1", confidence=74, factors=["Higher non-penalty xG", "Set-piece advantage", "City still leading field tilt"]),
    Prediction(match_id="match-002", headline="Madrid narrow favorite after first-half control", home_win=42, draw=31, away_win=27, projected_score="2-2", confidence=67, factors=["Madrid pass security", "Bayern transition threat", "Low foul risk for Madrid midfield"]),
]

competitions = [
    {"id": "premier-league", "name": "Premier League", "country": "England", "season": "2025/26", "clubs": 20, "fixtures": 380, "leaders": {"top_scorer": "Erling Haaland", "top_assists": "Bukayo Saka", "clean_sheets": "David Raya"}, "standings": [row.model_dump() for row in standings]},
    {"id": "champions-league", "name": "Champions League", "country": "Europe", "season": "2025/26", "clubs": 36, "fixtures": 189, "leaders": {"top_scorer": "Kylian Mbappe", "top_assists": "Jude Bellingham", "clean_sheets": "Thibaut Courtois"}, "standings": [
        {"rank": 1, "club": "Real Madrid", "played": 8, "wins": 6, "draws": 1, "losses": 1, "goal_difference": 13, "points": 19, "form": ["W", "W", "D", "W", "L"]},
        {"rank": 2, "club": "Bayern Munich", "played": 8, "wins": 5, "draws": 2, "losses": 1, "goal_difference": 10, "points": 17, "form": ["W", "D", "W", "W", "W"]},
        {"rank": 3, "club": "PSG", "played": 8, "wins": 5, "draws": 1, "losses": 2, "goal_difference": 8, "points": 16, "form": ["L", "W", "W", "D", "W"]},
    ]},
    {"id": "laliga", "name": "La Liga", "country": "Spain", "season": "2025/26", "clubs": 20, "fixtures": 380, "leaders": {"top_scorer": "Vinicius Junior", "top_assists": "Pedri", "clean_sheets": "Jan Oblak"}, "standings": [
        {"rank": 1, "club": "Real Madrid", "played": 30, "wins": 21, "draws": 6, "losses": 3, "goal_difference": 36, "points": 69, "form": ["W", "W", "W", "D", "W"]},
        {"rank": 2, "club": "Barcelona", "played": 30, "wins": 20, "draws": 5, "losses": 5, "goal_difference": 31, "points": 65, "form": ["W", "L", "W", "W", "D"]},
        {"rank": 3, "club": "Atletico Madrid", "played": 30, "wins": 17, "draws": 7, "losses": 6, "goal_difference": 22, "points": 58, "form": ["D", "W", "L", "W", "W"]},
    ]},
]

club_directory = [
    {"id": "ars", "name": "Arsenal", "league": "Premier League", "country": "England", "stadium": "Emirates Stadium", "manager": "Mikel Arteta", "founded": 1886, "position": 1, "rating": 88, "form": ["W", "W", "D", "W", "W"], "metrics": {"attack": 89, "midfield": 87, "defence": 85, "press": 91, "xg": 62.4, "xga": 31.2}, "squad": [{"name": "Bukayo Saka", "role": "RW", "age": 24, "rating": 8.1, "value": "EUR 120M"}, {"name": "Martin Odegaard", "role": "AM", "age": 27, "rating": 7.9, "value": "EUR 95M"}, {"name": "Declan Rice", "role": "DM", "age": 27, "rating": 7.8, "value": "EUR 110M"}, {"name": "William Saliba", "role": "CB", "age": 25, "rating": 7.7, "value": "EUR 85M"}], "fixtures": ["vs Liverpool", "at Chelsea", "vs Newcastle"]},
    {"id": "mci", "name": "Manchester City", "league": "Premier League", "country": "England", "stadium": "Etihad Stadium", "manager": "Pep Guardiola", "founded": 1880, "position": 2, "rating": 90, "form": ["W", "D", "W", "W", "L"], "metrics": {"attack": 92, "midfield": 91, "defence": 84, "press": 88, "xg": 64.7, "xga": 33.8}, "squad": [{"name": "Erling Haaland", "role": "ST", "age": 25, "rating": 8.3, "value": "EUR 180M"}, {"name": "Phil Foden", "role": "AM", "age": 25, "rating": 8.0, "value": "EUR 130M"}, {"name": "Rodri", "role": "DM", "age": 29, "rating": 8.2, "value": "EUR 120M"}, {"name": "Ruben Dias", "role": "CB", "age": 28, "rating": 7.5, "value": "EUR 75M"}], "fixtures": ["at Arsenal", "vs Spurs", "at Brighton"]},
    {"id": "rma", "name": "Real Madrid", "league": "La Liga", "country": "Spain", "stadium": "Santiago Bernabeu", "manager": "Xabi Alonso", "founded": 1902, "position": 1, "rating": 91, "form": ["W", "W", "W", "D", "W"], "metrics": {"attack": 93, "midfield": 89, "defence": 86, "press": 84, "xg": 67.9, "xga": 29.4}, "squad": [{"name": "Vinicius Junior", "role": "LW", "age": 25, "rating": 8.2, "value": "EUR 170M"}, {"name": "Jude Bellingham", "role": "CM", "age": 22, "rating": 8.4, "value": "EUR 180M"}, {"name": "Kylian Mbappe", "role": "ST", "age": 27, "rating": 8.5, "value": "EUR 180M"}, {"name": "Federico Valverde", "role": "CM", "age": 27, "rating": 7.8, "value": "EUR 110M"}], "fixtures": ["vs Barcelona", "at Sevilla", "vs Bayern"]},
    {"id": "bay", "name": "Bayern Munich", "league": "Bundesliga", "country": "Germany", "stadium": "Allianz Arena", "manager": "Vincent Kompany", "founded": 1900, "position": 1, "rating": 89, "form": ["W", "D", "W", "W", "W"], "metrics": {"attack": 90, "midfield": 86, "defence": 83, "press": 87, "xg": 65.3, "xga": 34.1}, "squad": [{"name": "Harry Kane", "role": "ST", "age": 32, "rating": 8.3, "value": "EUR 90M"}, {"name": "Jamal Musiala", "role": "AM", "age": 23, "rating": 8.1, "value": "EUR 140M"}, {"name": "Joshua Kimmich", "role": "CM", "age": 31, "rating": 7.7, "value": "EUR 55M"}, {"name": "Dayot Upamecano", "role": "CB", "age": 27, "rating": 7.3, "value": "EUR 50M"}], "fixtures": ["at Dortmund", "vs Leipzig", "at Madrid"]},
]

player_directory = [
    players[0].model_dump(),
    {"id": "haaland", "name": "Erling Haaland", "club": "Manchester City", "role": "Striker", "market_value": "EUR 180M", "stats": {"goals": 24, "assists": 5, "xg": 22.9, "xa": 3.8, "dribbles": 18, "pass_accuracy": 79}, "trend": [{"month": "Aug", "g+a": 4, "xg": 4.1}, {"month": "Sep", "g+a": 6, "xg": 5.9}, {"month": "Oct", "g+a": 5, "xg": 4.8}, {"month": "Nov", "g+a": 7, "xg": 6.2}, {"month": "Dec", "g+a": 7, "xg": 6.5}]},
    {"id": "bellingham", "name": "Jude Bellingham", "club": "Real Madrid", "role": "Central midfielder", "market_value": "EUR 180M", "stats": {"goals": 13, "assists": 9, "xg": 10.2, "xa": 8.1, "dribbles": 54, "pass_accuracy": 89}, "trend": [{"month": "Aug", "g+a": 3, "xg": 2.0}, {"month": "Sep", "g+a": 4, "xg": 2.7}, {"month": "Oct", "g+a": 5, "xg": 3.2}, {"month": "Nov", "g+a": 6, "xg": 3.8}, {"month": "Dec", "g+a": 4, "xg": 2.9}]},
    {"id": "musiala", "name": "Jamal Musiala", "club": "Bayern Munich", "role": "Attacking midfielder", "market_value": "EUR 140M", "stats": {"goals": 12, "assists": 12, "xg": 9.4, "xa": 10.7, "dribbles": 91, "pass_accuracy": 86}, "trend": [{"month": "Aug", "g+a": 2, "xg": 1.8}, {"month": "Sep", "g+a": 5, "xg": 3.0}, {"month": "Oct", "g+a": 4, "xg": 2.6}, {"month": "Nov", "g+a": 7, "xg": 3.9}, {"month": "Dec", "g+a": 6, "xg": 3.5}]},
]

news = [
    {"id": "n1", "type": "Transfer", "club": "Arsenal", "title": "Arsenal monitoring elite left-sided defender for summer window", "source": "Football IQ Desk", "time": "12m ago"},
    {"id": "n2", "type": "Injury", "club": "Manchester City", "title": "City staff optimistic over midfield return before run-in", "source": "Football IQ Desk", "time": "34m ago"},
    {"id": "n3", "type": "Team News", "club": "Real Madrid", "title": "Madrid expected to rotate full-backs before European decider", "source": "Football IQ Desk", "time": "1h ago"},
    {"id": "n4", "type": "Rumor", "club": "Bayern Munich", "title": "Bayern shortlist two pressing forwards as tactical priorities evolve", "source": "Football IQ Desk", "time": "2h ago"},
]

fantasy = [
    {"player": "Bukayo Saka", "club": "Arsenal", "price": 10.1, "captain_score": 91, "risk": "Low", "fixture": "LIV"},
    {"player": "Erling Haaland", "club": "Manchester City", "price": 14.2, "captain_score": 88, "risk": "Medium", "fixture": "ARS"},
    {"player": "Jamal Musiala", "club": "Bayern Munich", "price": 9.4, "captain_score": 84, "risk": "Low", "fixture": "BVB"},
    {"player": "Jude Bellingham", "club": "Real Madrid", "price": 10.8, "captain_score": 82, "risk": "Low", "fixture": "BAR"},
]

tactical = {
    "formation": [{"name": "GK", "x": 50, "y": 88}, {"name": "LB", "x": 18, "y": 68}, {"name": "CB", "x": 38, "y": 72}, {"name": "CB", "x": 62, "y": 72}, {"name": "RB", "x": 82, "y": 68}, {"name": "DM", "x": 50, "y": 54}, {"name": "CM", "x": 36, "y": 42}, {"name": "CM", "x": 64, "y": 42}, {"name": "LW", "x": 22, "y": 22}, {"name": "ST", "x": 50, "y": 16}, {"name": "RW", "x": 78, "y": 22}],
    "passing_network": [{"from": "CB", "to": "DM", "volume": 38}, {"from": "DM", "to": "CM", "volume": 31}, {"from": "CM", "to": "RW", "volume": 24}, {"from": "RB", "to": "RW", "volume": 29}, {"from": "LW", "to": "ST", "volume": 17}],
    "shot_zones": [{"zone": "Six-yard box", "shots": 3, "xg": 0.92}, {"zone": "Penalty spot", "shots": 6, "xg": 1.16}, {"zone": "Left channel", "shots": 5, "xg": 0.38}, {"zone": "Right channel", "shots": 4, "xg": 0.31}],
}
