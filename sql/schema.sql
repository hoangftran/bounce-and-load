CREATE TYPE session_domain AS ENUM (
  'basketball_skill',
  'basketball_class',
  'basketball_pickup',
  'strength_legs',
  'strength_upper',
  'zone2_run',
  'swim_recovery',
  'corrective'
);

CREATE TABLE daily_readiness (
  date             DATE PRIMARY KEY,

  -- Objective
  rmssd            NUMERIC,
  sleep_total_hrs  NUMERIC,
  body_weight_kg   NUMERIC,

  -- Subjective (1=tệ / 5=tốt)
  sleep_quality    INTEGER CHECK (sleep_quality    BETWEEN 1 AND 5),
  muscle_soreness  INTEGER CHECK (muscle_soreness  BETWEEN 1 AND 5),
  stress_level     INTEGER CHECK (stress_level     BETWEEN 1 AND 5),
  motivation_level INTEGER CHECK (motivation_level BETWEEN 1 AND 5),

  created_at TIMESTAMPTZ DEFAULT NOW()
);
-- CMJ normalized table: mỗi row là một trial
CREATE TABLE cmj_tests (
  id             SERIAL PRIMARY KEY,
  date           DATE    NOT NULL,
  trial_number   INTEGER NOT NULL CHECK (trial_number > 0),
  height_cm      NUMERIC NOT NULL,

  -- Future columns (nullable)
  flight_time_ms NUMERIC,
  velocity_mps   NUMERIC,
  rsi_mod        NUMERIC,

  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (date, trial_number)
);

CREATE INDEX idx_cmj_date ON cmj_tests (date);

CREATE TABLE training_sessions (
  id           SERIAL  PRIMARY KEY,
  date         DATE    NOT NULL,
  domain       session_domain NOT NULL,
  duration_min INTEGER CHECK (duration_min > 0),
  srpe         INTEGER CHECK (srpe BETWEEN 1 AND 10),
  shot_quality INTEGER CHECK (shot_quality BETWEEN 1 AND 5),
  note         TEXT,
  created_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_sessions_date ON training_sessions (date);