from pydantic import BaseModel


class TeamSummary(BaseModel):
    id: str
    name: str
    short_name: str
    logo: str
    color: str


class MatchEvent(BaseModel):
    minute: int
    team: str
    type: str
    label: str
    player: str


class MatchStats(BaseModel):
    possession_home: int
    possession_away: int
    shots_home: int
    shots_away: int
    xg_home: float
    xg_away: float
    pass_accuracy_home: int
    pass_accuracy_away: int
    corners_home: int
    corners_away: int
    fouls_home: int
    fouls_away: int


class LiveMatch(BaseModel):
    id: str
    league: str
    status: str
    minute: int
    home: TeamSummary
    away: TeamSummary
    home_score: int
    away_score: int
    venue: str
    stats: MatchStats
    timeline: list[MatchEvent]


class StandingRow(BaseModel):
    rank: int
    club: str
    played: int
    wins: int
    draws: int
    losses: int
    goal_difference: int
    points: int
    form: list[str]


class ClubProfile(BaseModel):
    id: str
    name: str
    league: str
    position: int
    form: list[str]
    metrics: dict[str, float | int]
    top_players: list[dict[str, str | int | float]]


class PlayerProfile(BaseModel):
    id: str
    name: str
    club: str
    role: str
    market_value: str
    stats: dict[str, float | int]
    trend: list[dict[str, str | int | float]]


class Prediction(BaseModel):
    match_id: str
    headline: str
    home_win: int
    draw: int
    away_win: int
    projected_score: str
    confidence: int
    factors: list[str]
