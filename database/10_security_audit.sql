WITH security_checks AS (

    SELECT
        'AI reader cannot access commerce schema' AS test_name,
        NOT has_schema_privilege(
            'queryintel_ai_reader',
            'commerce',
            'USAGE'
        ) AS passed

    UNION ALL

    SELECT
        'AI reader cannot access application schema',
        NOT has_schema_privilege(
            'queryintel_ai_reader',
            'app',
            'USAGE'
        )

    UNION ALL

    SELECT
        'AI reader can access analytics schema',
        has_schema_privilege(
            'queryintel_ai_reader',
            'analytics',
            'USAGE'
        )

    UNION ALL

    SELECT
        'AI reader can select approved analytics views',
        BOOL_AND(
            has_table_privilege(
                'queryintel_ai_reader',
                view_name,
                'SELECT'
            )
        )
    FROM (
        VALUES
            ('analytics.sales_facts'),
            ('analytics.order_facts'),
            ('analytics.customer_dim'),
            ('analytics.product_dim'),
            ('analytics.payment_facts')
    ) AS approved_views(view_name)

    UNION ALL

    SELECT
        'AI reader cannot read customer PII',
        NOT has_any_column_privilege(
            'queryintel_ai_reader',
            'commerce.customers',
            'SELECT'
        )

    UNION ALL

    SELECT
        'AI reader cannot read authentication data',
        NOT has_any_column_privilege(
            'queryintel_ai_reader',
            'app.users',
            'SELECT'
        )

    UNION ALL

    SELECT
        'AI reader cannot insert orders',
        NOT has_any_column_privilege(
            'queryintel_ai_reader',
            'commerce.orders',
            'INSERT'
        )

    UNION ALL

    SELECT
        'AI reader cannot update orders',
        NOT has_any_column_privilege(
            'queryintel_ai_reader',
            'commerce.orders',
            'UPDATE'
        )

    UNION ALL

    SELECT
        'AI reader cannot delete orders',
        NOT has_table_privilege(
            'queryintel_ai_reader',
            'commerce.orders',
            'DELETE'
        )

    UNION ALL

    SELECT
        'AI reader cannot truncate orders',
        NOT has_table_privilege(
            'queryintel_ai_reader',
            'commerce.orders',
            'TRUNCATE'
        )

    UNION ALL

    SELECT
        'AI reader cannot create temporary tables',
        NOT has_database_privilege(
            'queryintel_ai_reader',
            current_database(),
            'TEMPORARY'
        )

    UNION ALL

    SELECT
        'AI reader cannot create analytics objects',
        NOT has_schema_privilege(
            'queryintel_ai_reader',
            'analytics',
            'CREATE'
        )

    UNION ALL

    SELECT
        'AI reader has no elevated role attributes',
        NOT (
            rolsuper
            OR rolcreatedb
            OR rolcreaterole
            OR rolreplication
            OR rolbypassrls
        )
    FROM pg_roles
    WHERE rolname = 'queryintel_ai_reader'

    UNION ALL

    SELECT
        'Application role cannot access commerce schema',
        NOT has_schema_privilege(
            'queryintel_app',
            'commerce',
            'USAGE'
        )

    UNION ALL

    SELECT
        'Application role cannot access analytics schema',
        NOT has_schema_privilege(
            'queryintel_app',
            'analytics',
            'USAGE'
        )

    UNION ALL

    SELECT
        'Application role can access user records',
        has_table_privilege(
            'queryintel_app',
            'app.users',
            'SELECT'
        )

    UNION ALL

    SELECT
        'Application role cannot promote users',
        NOT has_column_privilege(
            'queryintel_app',
            'app.users',
            'role',
            'UPDATE'
        )

    UNION ALL

    SELECT
        'Application role cannot delete users',
        NOT has_table_privilege(
            'queryintel_app',
            'app.users',
            'DELETE'
        )

    UNION ALL

    SELECT
        'Application role cannot modify audit logs',
        NOT has_any_column_privilege(
            'queryintel_app',
            'app.audit_logs',
            'UPDATE'
        )

    UNION ALL

    SELECT
        'Application role cannot delete audit logs',
        NOT has_table_privilege(
            'queryintel_app',
            'app.audit_logs',
            'DELETE'
        )

)

SELECT
    ROW_NUMBER() OVER () AS test_id,
    test_name,
    CASE
        WHEN passed IS TRUE THEN 'PASS'
        ELSE 'FAIL'
    END AS result
FROM security_checks;
