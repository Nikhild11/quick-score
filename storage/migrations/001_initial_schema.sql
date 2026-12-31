PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS teams (
    team_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS players (
    player_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS team_players (
    team_id TEXT NOT NULL,
    player_id TEXT NOT NULL,
    PRIMARY KEY (team_id, player_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id)
);

CREATE TABLE IF NOT EXISTS matches (
    match_id TEXT PRIMARY KEY,
    mode TEXT NOT NULL CHECK (mode IN ('quick', 'stats')),
    status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed', 'abandoned')),
    team_a_id TEXT,
    team_b_id TEXT,
    team_a_name TEXT NOT NULL,
    team_b_name TEXT NOT NULL,
    overs INTEGER NOT NULL,
    players_per_team INTEGER NOT NULL,
    wide_penalty INTEGER NOT NULL DEFAULT 0,
    no_ball_penalty INTEGER NOT NULL DEFAULT 0,
    toss_winner TEXT,
    toss_decision TEXT,
    winner_team_id TEXT,
    created_at TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS innings (
    innings_id TEXT PRIMARY KEY,
    match_id TEXT NOT NULL,
    innings_number INTEGER NOT NULL,
    batting_team_id TEXT,
    batting_team_name TEXT NOT NULL,
    runs INTEGER NOT NULL DEFAULT 0,
    wickets INTEGER NOT NULL DEFAULT 0,
    balls INTEGER NOT NULL DEFAULT 0,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    UNIQUE (match_id, innings_number),
    FOREIGN KEY (match_id) REFERENCES matches(match_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS deliveries (
    delivery_id TEXT PRIMARY KEY,
    match_id TEXT NOT NULL,
    innings_id TEXT NOT NULL,
    ball_number INTEGER NOT NULL,
    over_number INTEGER NOT NULL,
    display TEXT NOT NULL,
    striker_id TEXT,
    non_striker_id TEXT,
    bowler_id TEXT,
    batter_runs INTEGER NOT NULL DEFAULT 0,
    extra_runs INTEGER NOT NULL DEFAULT 0,
    total_runs INTEGER NOT NULL DEFAULT 0,
    extra_type TEXT NOT NULL DEFAULT 'none',
    is_legal_ball INTEGER NOT NULL DEFAULT 1,
    wicket_type TEXT,
    player_out_id TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (match_id) REFERENCES matches(match_id) ON DELETE CASCADE,
    FOREIGN KEY (innings_id) REFERENCES innings(innings_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_matches_created_at ON matches(created_at);
CREATE INDEX IF NOT EXISTS idx_innings_match ON innings(match_id);
CREATE INDEX IF NOT EXISTS idx_deliveries_innings ON deliveries(innings_id, ball_number);
