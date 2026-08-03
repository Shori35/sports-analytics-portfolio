-- schema.sql — analytical schema for the sports-analytics warehouse (PostgreSQL).
-- Loaded by 01_load.py after (re)creating the `sports` schema. Column types and keys are
-- declared explicitly (DDL) to mirror the data marts in warehouse/marts/.

DROP SCHEMA IF EXISTS sports CASCADE;
CREATE SCHEMA sports;

-- Dimension: catalog of every analysis in the portfolio -------------------
CREATE TABLE sports.dim_analyses (
    analysis_id   INT PRIMARY KEY,
    sport         TEXT NOT NULL,
    analysis      TEXT NOT NULL,
    technique     TEXT,
    data_source   TEXT,
    is_signature  SMALLINT DEFAULT 0
);

-- Fact: MLB hitter seasons (Statcast expected stats + batted-ball quality) --
CREATE TABLE sports.mlb_hitter_seasons (
    player_id         INT,
    player            TEXT,
    year              INT,
    pa                INT,
    ba                NUMERIC(5,3),
    woba              NUMERIC(5,3),
    xwoba             NUMERIC(5,3),
    woba_minus_xwoba  NUMERIC(5,3),
    xslg              NUMERIC(5,3),
    barrel_pct        NUMERIC(6,3),
    avg_ev            NUMERIC(6,3),
    hardhit_pct       NUMERIC(6,3),
    sweetspot_pct     NUMERIC(6,3),
    PRIMARY KEY (player_id, year)
);

-- Fact: NBA player seasons (2013-14 .. 2024-25 rotation players) -----------
CREATE TABLE sports.nba_player_seasons (
    player_id  INT,
    player     TEXT,
    season     TEXT,
    age        INT,
    gp         INT,
    min        NUMERIC(8,2),
    pts        INT,
    reb        INT,
    ast        INT,
    stl        INT,
    blk        INT,
    tov        INT,
    pts36      NUMERIC(6,2),
    ts_pct     NUMERIC(5,1),
    PRIMARY KEY (player_id, season)
);

-- Fact: NFL QB season (2025 regular season, >=200 dropbacks) ---------------
CREATE TABLE sports.nfl_qb_2025 (
    player_id     TEXT PRIMARY KEY,
    player        TEXT,
    team          TEXT,
    dropbacks     INT,
    epa_per_db    NUMERIC(7,4),
    cpoe          NUMERIC(7,4),
    success_rate  NUMERIC(6,4),
    pass_td       INT,
    interception  INT,
    sacks         INT
);

-- Fact: MLB fielding OAA (2026, qualified fielders) -----------------------
CREATE TABLE sports.mlb_fielding_oaa (
    player_id                    INT PRIMARY KEY,
    player                       TEXT,
    team                         TEXT,
    position                     TEXT,
    oaa                          INT,
    runs_prevented               INT,
    actual_success_rate          NUMERIC(6,2),
    adj_estimated_success_rate   NUMERIC(6,2)
);

-- Fact: NBA clutch vs overall (2025-26) -----------------------------------
CREATE TABLE sports.nba_clutch (
    player_id    INT PRIMARY KEY,
    player       TEXT,
    team         TEXT,
    clutch_gp    INT,
    clutch_min   NUMERIC(7,1),
    clutch_pts   INT,
    clutch_fga   INT,
    clutch_ts    NUMERIC(6,4),
    overall_ts   NUMERIC(6,4),
    ts_delta     NUMERIC(6,4)
);
