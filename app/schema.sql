-- ValoPlay - Esquema de base de datos (SQLite)
-- Catálogo (se carga desde valorant-api.com o desde el snapshot local)
CREATE TABLE IF NOT EXISTS agents (
    uuid          TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    description   TEXT,
    role          TEXT NOT NULL,
    role_icon     TEXT,
    icon          TEXT,
    portrait      TEXT,
    killfeed_icon TEXT,
    background    TEXT,
    release_year  INTEGER,
    colors        TEXT
);

CREATE TABLE IF NOT EXISTS abilities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_uuid  TEXT NOT NULL REFERENCES agents(uuid) ON DELETE CASCADE,
    slot        TEXT NOT NULL,          -- C, Q, E, X
    name        TEXT NOT NULL,
    description TEXT,
    icon        TEXT
);

CREATE TABLE IF NOT EXISTS weapons (
    uuid          TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,
    cost          INTEGER NOT NULL DEFAULT 0,
    icon          TEXT,
    killfeed_icon TEXT
);

CREATE TABLE IF NOT EXISTS skins (
    uuid        TEXT PRIMARY KEY,
    weapon_uuid TEXT NOT NULL REFERENCES weapons(uuid) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    image       TEXT NOT NULL
);

-- Datos propios de la aplicación
CREATE TABLE IF NOT EXISTS challenges (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    text       TEXT NOT NULL UNIQUE,
    is_custom  INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS roulette_spins (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    result     TEXT NOT NULL,           -- JSON con asignaciones y desafío
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS game_sessions (
    id           TEXT PRIMARY KEY,
    mode         TEXT NOT NULL,         -- agente | habilidad | arma | skin
    answer       TEXT NOT NULL,         -- nunca se envía al cliente mientras se juega
    extra        TEXT NOT NULL DEFAULT '{}',
    attempts     INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL,
    status       TEXT NOT NULL DEFAULT 'playing',  -- playing | won | lost
    score        INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scores (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id    TEXT NOT NULL UNIQUE REFERENCES game_sessions(id),
    nickname   TEXT NOT NULL,
    mode       TEXT NOT NULL,
    points     INTEGER NOT NULL,
    won        INTEGER NOT NULL,
    attempts   INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS killfeeds (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    author     TEXT,
    entries    TEXT NOT NULL,           -- JSON con las filas del feed
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rooms (
    code        TEXT PRIMARY KEY,
    turn        INTEGER NOT NULL DEFAULT 1,
    winner_slot INTEGER,
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS room_players (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    room_code    TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
    slot         INTEGER NOT NULL,
    name         TEXT NOT NULL,
    token        TEXT NOT NULL UNIQUE,
    secret_agent TEXT,
    UNIQUE (room_code, slot)
);

CREATE TABLE IF NOT EXISTS room_messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    room_code  TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
    slot       INTEGER NOT NULL,
    text       TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aim_scores (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nickname      TEXT NOT NULL,
    difficulty    TEXT NOT NULL,        -- facil | normal | dificil
    score         INTEGER NOT NULL,
    hits          INTEGER NOT NULL,
    misses        INTEGER NOT NULL,     -- clics fuera del objetivo
    expired       INTEGER NOT NULL,     -- objetivos que desaparecieron sin disparar
    accuracy      REAL NOT NULL,        -- aciertos / disparos (0..1)
    avg_reaction  INTEGER NOT NULL,     -- ms
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_aim_diff_score ON aim_scores(difficulty, score DESC);
CREATE INDEX IF NOT EXISTS idx_abilities_agent ON abilities(agent_uuid);
CREATE INDEX IF NOT EXISTS idx_skins_weapon   ON skins(weapon_uuid);
CREATE INDEX IF NOT EXISTS idx_scores_mode    ON scores(mode);
CREATE INDEX IF NOT EXISTS idx_messages_room  ON room_messages(room_code);
