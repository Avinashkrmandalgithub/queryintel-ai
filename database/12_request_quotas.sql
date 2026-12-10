BEGIN;

CREATE TABLE IF NOT EXISTS app.request_quotas (
    scope TEXT NOT NULL,

    window_start TIMESTAMP WITHOUT TIME ZONE
        NOT NULL,

    used INTEGER NOT NULL DEFAULT 0
        CHECK (used >= 0),

    PRIMARY KEY (scope, window_start),

    CHECK (
        scope IN (
            'ai_generation',
            'report_export',
            'login'
        )
    )
);

REVOKE ALL
ON app.request_quotas
FROM PUBLIC, queryintel_ai_reader;

GRANT SELECT, INSERT
ON app.request_quotas
TO queryintel_app;

GRANT UPDATE (used)
ON app.request_quotas
TO queryintel_app;

COMMIT;
