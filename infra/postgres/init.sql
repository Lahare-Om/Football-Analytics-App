CREATE TABLE IF NOT EXISTS platform_bootstrap (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO platform_bootstrap (name)
VALUES ('football-intelligence-platform')
ON CONFLICT DO NOTHING;
