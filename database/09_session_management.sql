BEGIN;

ALTER TABLE app.query_sessions
ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMPTZ;

CREATE INDEX IF NOT EXISTS idx_sessions_active_user_updated
ON app.query_sessions (
    user_id,
    updated_at DESC,
    id DESC
)
WHERE deleted_at IS NULL;

COMMIT;
