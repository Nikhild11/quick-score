"""Shared data shapes used by the application and persistence layers."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class MatchRecord:
    match_id: str
    mode: str
    status: str
    team_a_name: str
    team_b_name: str
    overs: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class DeliveryRecord:
    delivery_id: str
    match_id: str
    innings_id: str
    ball_number: int
    over_number: int
    total_runs: int
    is_legal_ball: bool
    extra_type: str = "none"
    wicket_type: Optional[str] = None
