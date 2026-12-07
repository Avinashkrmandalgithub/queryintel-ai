-- Project: QueryIntel AI
-- Module: Application Database

BEGIN;

-- 1. USERS

CREATE TABLE app.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,

    role TEXT NOT NULL DEFAULT 'analyst'
        CHECK (role IN ('admin', 'analyst', 'manager')),

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 2. QUERY SESSIONS

CREATE TABLE app.query_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES app.users(id) ON DELETE RESTRICT,

    title TEXT NOT NULL DEFAULT 'New conversation',

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 3. QUERY HISTORY

CREATE TABLE app.query_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    session_id UUID NOT NULL
        REFERENCES app.query_sessions(id)
        ON DELETE RESTRICT,

    question TEXT NOT NULL,

    clarified_question TEXT,

    generated_sql TEXT,

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending',
            'clarification_required',
            'success',
            'rejected',
            'failed'
        )),

    model_name TEXT,

    execution_time_ms NUMERIC(12, 3)
        CHECK (execution_time_ms >= 0),

    total_latency_ms NUMERIC(12, 3)
        CHECK (total_latency_ms >= 0),

    row_count INTEGER
        CHECK (row_count >= 0),

    input_tokens INTEGER
        CHECK (input_tokens >= 0),

    output_tokens INTEGER
        CHECK (output_tokens >= 0),

    error_message TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 4. AUDIT LOGS

CREATE TABLE app.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID
        REFERENCES app.users(id)
        ON DELETE RESTRICT,

    event_type TEXT NOT NULL,

    severity TEXT NOT NULL DEFAULT 'info'
        CHECK (severity IN (
            'info', 'warning', 'error', 'critical'
        )),

    details JSONB NOT NULL DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 5. EVALUATION RUNS

CREATE TABLE app.evaluation_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    run_name TEXT NOT NULL,

    model_name TEXT NOT NULL,

    configuration JSONB NOT NULL DEFAULT '{}'::JSONB,

    total_cases INTEGER NOT NULL DEFAULT 0
        CHECK (total_cases >= 0),

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    completed_at TIMESTAMPTZ,

    CHECK (
        completed_at IS NULL
        OR completed_at >= started_at
    )
);


-- 6. EVALUATION RESULTS

CREATE TABLE app.evaluation_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    run_id UUID NOT NULL
        REFERENCES app.evaluation_runs(id)
        ON DELETE RESTRICT,

    case_id TEXT NOT NULL,

    question TEXT NOT NULL,

    expected_sql TEXT,

    generated_sql TEXT,

    expected_result JSONB,

    actual_result JSONB,

    execution_correct BOOLEAN,

    sql_valid BOOLEAN,

    clarification_correct BOOLEAN,

    security_passed BOOLEAN,

    latency_ms NUMERIC(12, 3)
        CHECK (latency_ms >= 0),

    error_message TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (run_id, case_id)
);


-- INDEXES

CREATE INDEX idx_sessions_user_id
ON app.query_sessions(user_id);

CREATE INDEX idx_history_session_date
ON app.query_history(session_id, created_at DESC);

CREATE INDEX idx_audit_created_at
ON app.audit_logs(created_at DESC);

CREATE INDEX idx_audit_event_type
ON app.audit_logs(event_type);

COMMIT;
