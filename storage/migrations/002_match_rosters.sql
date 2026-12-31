CREATE TABLE IF NOT EXISTS match_players (
    match_id TEXT NOT NULL,
    team_id TEXT,
    player_id TEXT NOT NULL,
    player_name TEXT NOT NULL,
    batting_order INTEGER,
    PRIMARY KEY (match_id, player_id),
    FOREIGN KEY (match_id) REFERENCES matches(match_id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id)
);

CREATE INDEX IF NOT EXISTS idx_match_players_match
ON match_players(match_id);
