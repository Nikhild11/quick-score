"""Persistence operations for matches, innings, and deliveries."""
from datetime import datetime, timezone
import uuid

from storage.database import transaction


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class MatchRepository:
    def __init__(self, db_path=None):
        self.db_path = db_path

    def create_match(self, config, mode="quick"):
        match_id = str(uuid.uuid4())
        now = utc_now()
        with transaction(self.db_path) as db:
            db.execute(
                """INSERT INTO matches
                (match_id, mode, status, team_a_name, team_b_name, overs,
                 players_per_team, wide_penalty, no_ball_penalty, toss_winner,
                 toss_decision, created_at, started_at, updated_at)
                VALUES (?, ?, 'in_progress', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (match_id, mode, config["team_a"], config["team_b"], config["overs"],
                 config["players"], config.get("wide_penalty", 0),
                 config.get("no_ball_penalty", 0), config.get("toss_winner"),
                 config.get("toss_decision"), now, now, now),
            )
        return match_id

    def create_innings(self, match_id, innings_number, batting_team_name):
        innings_id = str(uuid.uuid4())
        now = utc_now()
        with transaction(self.db_path) as db:
            db.execute(
                """INSERT INTO innings
                (innings_id, match_id, innings_number, batting_team_name, started_at)
                VALUES (?, ?, ?, ?, ?)""",
                (innings_id, match_id, innings_number, batting_team_name, now),
            )
            db.execute("UPDATE matches SET updated_at = ? WHERE match_id = ?", (now, match_id))
        return innings_id

    def save_delivery(self, match_id, innings_id, state, delivery, kind="normal"):
        now = utc_now()
        with transaction(self.db_path) as db:
            ball_number = db.execute(
                "SELECT COALESCE(MAX(ball_number), 0) + 1 FROM deliveries WHERE innings_id = ?",
                (innings_id,),
            ).fetchone()[0]
            extra_type = kind if kind in ("wide", "noball") else "none"
            wicket_type = "unknown" if kind == "wicket" else None
            db.execute(
                """INSERT INTO deliveries
                (delivery_id, match_id, innings_id, ball_number, over_number, display,
                 batter_runs, extra_runs, total_runs, extra_type, is_legal_ball,
                 wicket_type, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (str(uuid.uuid4()), match_id, innings_id, ball_number,
                 delivery["over"], delivery["display"],
                 delivery.get("batter_runs", delivery.get("runs", 0)),
                 delivery.get("penalty", 0),
                 delivery.get("total_runs", delivery.get("runs", 0) + delivery.get("penalty", 0)),
                 extra_type, int(delivery.get("legal", True)), wicket_type, now),
            )
            self._update_innings(db, innings_id, state, now)
            db.execute("UPDATE matches SET updated_at = ? WHERE match_id = ?", (now, match_id))

    def update_innings(self, innings_id, state, completed=False):
        now = utc_now()
        with transaction(self.db_path) as db:
            self._update_innings(db, innings_id, state, now, completed)
            db.execute("UPDATE matches SET updated_at = ? WHERE match_id = ?", (now, self._match_id(db, innings_id)))

    def delete_last_delivery(self, match_id, innings_id, state):
        now = utc_now()
        with transaction(self.db_path) as db:
            db.execute(
                "DELETE FROM deliveries WHERE delivery_id = (SELECT delivery_id FROM deliveries WHERE innings_id = ? ORDER BY created_at DESC, rowid DESC LIMIT 1)",
                (innings_id,),
            )
            self._update_innings(db, innings_id, state, now)
            db.execute("UPDATE matches SET updated_at = ? WHERE match_id = ?", (now, match_id))

    def complete_match(self, match_id, winner_team_id=None):
        now = utc_now()
        with transaction(self.db_path) as db:
            db.execute(
                "UPDATE matches SET status = 'completed', winner_team_id = ?, completed_at = ?, updated_at = ? WHERE match_id = ?",
                (winner_team_id, now, now, match_id),
            )

    def reopen_match(self, match_id):
        now = utc_now()
        with transaction(self.db_path) as db:
            db.execute(
                "UPDATE matches SET status = 'in_progress', completed_at = NULL, updated_at = ? WHERE match_id = ?",
                (now, match_id),
            )

    def list_completed_matches(self, mode=None):
        """Return completed matches with their innings, newest first."""
        from storage.database import connect, initialize_database

        db = connect(self.db_path)
        try:
            initialize_database(db)
            query = "SELECT * FROM matches WHERE status = 'completed'"
            params = []
            if mode in ("quick", "stats"):
                query += " AND mode = ?"
                params.append(mode)
            query += " ORDER BY completed_at DESC, created_at DESC"
            matches = []
            for match in db.execute(query, params).fetchall():
                item = dict(match)
                item["innings"] = [
                    dict(innings) for innings in db.execute(
                        "SELECT * FROM innings WHERE match_id = ? ORDER BY innings_number",
                        (match["match_id"],),
                    ).fetchall()
                ]
                matches.append(item)
            return matches
        finally:
            db.close()

    def _update_innings(self, db, innings_id, state, now, completed=False):
        db.execute(
            "UPDATE innings SET runs = ?, wickets = ?, balls = ?, completed_at = CASE WHEN ? THEN ? ELSE completed_at END WHERE innings_id = ?",
            (state.runs, state.wickets, state.balls, int(completed), now, innings_id),
        )

    @staticmethod
    def _match_id(db, innings_id):
        row = db.execute("SELECT match_id FROM innings WHERE innings_id = ?", (innings_id,)).fetchone()
        return row["match_id"]
