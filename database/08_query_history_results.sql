BEGIN;

ALTER TABLE app.query_history
ADD COLUMN IF NOT EXISTS result_payload JSONB;

COMMIT;
