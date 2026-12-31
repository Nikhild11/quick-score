"""Pure match rules and state management, independent of Flet UI."""
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MatchConfig:
    team_a: str
    team_b: str
    overs: int
    players: int
    wide_penalty: int = 0
    no_ball_penalty: int = 0
    max_wickets: int = 10

    def __post_init__(self):
        if not self.team_a.strip() or not self.team_b.strip(): raise ValueError("Team names are required")
        if self.team_a.casefold() == self.team_b.casefold(): raise ValueError("Team names must be different")
        if not 1 <= self.overs <= 50: raise ValueError("Overs must be between 1 and 50")
        if self.players < 2: raise ValueError("Each team needs at least 2 players")
        if not 0 <= self.wide_penalty <= 2 or not 0 <= self.no_ball_penalty <= 2: raise ValueError("Penalty must be between 0 and 2")


@dataclass
class MatchState:
    runs: int = 0
    wickets: int = 0
    balls: int = 0
    deliveries: list = field(default_factory=list)
    history: list = field(default_factory=list)

    def overs(self): return f"{self.balls // 6}.{self.balls % 6}"
    def completed(self, config, target=None): return ((target is not None and self.runs >= target) or self.wickets >= config.max_wickets or self.balls >= config.overs * 6)
    def save(self): self.history.append((self.runs, self.wickets, self.balls, [item.copy() for item in self.deliveries]))
    def undo(self):
        if not self.history: return False
        self.runs, self.wickets, self.balls, deliveries = self.history.pop()
        self.deliveries = [item.copy() for item in deliveries]
        logger.info("Delivery undone; score restored to %s/%s", self.runs, self.wickets)
        return True
    def record(self, runs=0, kind="normal", legal=True, display=None, penalty=0):
        self.save(); self.runs += runs + penalty; over = self.balls // 6
        if legal: self.balls += 1
        self.deliveries.append({
            "display": display or str(runs), "over": over, "runs": runs,
            "penalty": penalty, "total_runs": runs + penalty,
            "legal": legal, "kind": kind,
        })
        logger.info("Recorded %s: %s/%s (%s balls)", kind, self.runs, self.wickets, self.balls)
    def record_wicket(self):
        self.save(); self.deliveries.append({
            "display": "W", "over": self.balls // 6, "runs": 0,
            "penalty": 0, "total_runs": 0, "legal": True, "kind": "wicket",
        }); self.wickets += 1; self.balls += 1
        logger.info("Wicket recorded: %s/%s", self.runs, self.wickets)
