import pytest
from core.match_engine import MatchConfig, MatchState


@pytest.fixture
def config():
    return MatchConfig("Team A", "Team B", overs=1, players=6, wide_penalty=1, no_ball_penalty=1)


def test_normal_runs_and_boundaries(config):
    state = MatchState(); state.record(4, display="4"); state.record(6, display="6")
    assert (state.runs, state.balls) == (10, 2)


def test_wide_and_no_ball_do_not_consume_legal_balls(config):
    state = MatchState(); state.record(0, kind="wide", legal=False, display="wd", penalty=1); state.record(2, kind="noball", legal=False, display="NB+2", penalty=1)
    assert (state.runs, state.balls) == (4, 0)


def test_wicket_consumes_ball(config):
    state = MatchState(); state.record_wicket()
    assert (state.wickets, state.balls) == (1, 1)


def test_undo_restores_previous_delivery(config):
    state = MatchState(); state.record(4, display="4")
    assert state.undo() is True; assert (state.runs, state.balls, state.deliveries) == (0, 0, []); assert state.undo() is False


def test_innings_completion_by_overs(config):
    state = MatchState()
    for _ in range(6): state.record(0, display="0")
    assert state.completed(config)


def test_target_completion(config):
    state = MatchState(); state.record(4, display="4")
    assert state.completed(config, target=4)


def test_invalid_config_is_rejected():
    with pytest.raises(ValueError): MatchConfig("Team A", "team a", 1, 6)
    with pytest.raises(ValueError): MatchConfig("Team A", "Team B", 1, 6, wide_penalty=3)
