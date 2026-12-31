"""Application service joining the match engine to persistence."""
from storage.repositories.match_repository import MatchRepository


class MatchService:
    def __init__(self, db_path=None):
        self.repository = MatchRepository(db_path)

    def start_quick_match(self, config, batting_team):
        match_id = self.repository.create_match(config, mode="quick")
        innings_id = self.repository.create_innings(match_id, 1, batting_team)
        return match_id, innings_id

    def start_innings(self, match_id, innings_number, batting_team):
        return self.repository.create_innings(match_id, innings_number, batting_team)

    def save_delivery(self, match_id, innings_id, state, delivery, kind="normal"):
        self.repository.save_delivery(match_id, innings_id, state, delivery, kind)

    def undo_last_delivery(self, match_id, innings_id, state):
        self.repository.delete_last_delivery(match_id, innings_id, state)

    def complete_innings(self, innings_id, state):
        self.repository.update_innings(innings_id, state, completed=True)

    def complete_match(self, match_id, winner_team_id=None):
        self.repository.complete_match(match_id, winner_team_id)

    def reopen_match(self, match_id):
        self.repository.reopen_match(match_id)
