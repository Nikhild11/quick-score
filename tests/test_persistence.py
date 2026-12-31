from core.match_engine import MatchState
from core.match_service import MatchService
from storage.database import connect, initialize_database


def test_quick_match_persists_match_innings_and_delivery(tmp_path):
    db_path = tmp_path / "quickscore.db"
    service = MatchService(db_path)
    config = {
        "team_a": "Team A", "team_b": "Team B", "overs": 1, "players": 6,
        "wide_penalty": 1, "no_ball_penalty": 1,
        "toss_winner": "Team A", "toss_decision": "bat",
    }
    match_id, innings_id = service.start_quick_match(config, "Team A")
    state = MatchState()
    state.record(4, display="4")
    service.save_delivery(match_id, innings_id, state, state.deliveries[-1])

    db = connect(db_path)
    initialize_database(db)
    match = db.execute("SELECT * FROM matches WHERE match_id = ?", (match_id,)).fetchone()
    innings = db.execute("SELECT * FROM innings WHERE innings_id = ?", (innings_id,)).fetchone()
    delivery = db.execute("SELECT * FROM deliveries WHERE innings_id = ?", (innings_id,)).fetchone()
    db.close()

    assert match["mode"] == "quick"
    assert match["status"] == "in_progress"
    assert innings["runs"] == 4
    assert delivery["total_runs"] == 4
    assert delivery["is_legal_ball"] == 1


def test_undo_removes_last_persisted_delivery(tmp_path):
    db_path = tmp_path / "quickscore.db"
    service = MatchService(db_path)
    config = {"team_a": "A", "team_b": "B", "overs": 1, "players": 2}
    match_id, innings_id = service.start_quick_match(config, "A")
    state = MatchState()
    state.record(6, display="6")
    service.save_delivery(match_id, innings_id, state, state.deliveries[-1])

    state.undo()
    service.undo_last_delivery(match_id, innings_id, state)

    db = connect(db_path)
    initialize_database(db)
    assert db.execute("SELECT COUNT(*) FROM deliveries").fetchone()[0] == 0
    assert db.execute("SELECT runs FROM innings WHERE innings_id = ?", (innings_id,)).fetchone()[0] == 0
    db.close()
