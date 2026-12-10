
# QueryIntel AI — Security Architecture

## 1. Security Objectives

The system is designed to:

- Prevent unauthorized database modification.
- Restrict access to sensitive database records.
- Enforce conversation ownership.
- Validate AI-generated SQL.
- Limit database execution resources.
- Maintain application audit records.

## 2. Defense-in-Depth Strategy

```mermaid
flowchart TD
    A[Authenticated Request]
    A --> B[Authorization and Ownership]
    B --> C[Schema-Grounded AI Generation]
    C --> D[SQL AST Validation]
    D --> E[Restricted Database Role]
    E --> F[Read-Only Transaction]
    F --> G[Timeout and Result Limits]
    G --> H[Results and Audit Records]
```

## 3. Authentication

Authentication uses JSON Web Tokens with expiration,
signature validation, issuer and audience validation.

Passwords are hashed using Argon2.

Browser authentication uses an HttpOnly cookie with
SameSite Strict and a required application header.

Bearer token authentication remains available for
programmatic API clients.

## 4. Authorization

Application roles:

- Admin
- Manager
- Analyst

Protected endpoints require a valid authenticated user.

Conversation operations enforce user ownership.

Cross-user retrieval, modification, deletion, and
query submission are rejected.

## 5. SQL Security

Generated SQL is inspected using SQLGlot.

The validator restricts execution to supported
read-only SELECT statements using approved views.

Restricted operations include:

- Data modification statements
- Data definition statements
- Multiple SQL statements
- Unauthorized schemas and tables
- Unapproved functions
- SELECT INTO
- Row-locking operations
- Unrestricted wildcard selection

The AI prompt is not treated as the primary
security boundary.

## 6. Database Privileges

The analytics reader cannot access the commerce or
application schemas directly.

It is restricted to approved analytical views.

The application role cannot modify user roles or
update and delete audit records through its grants.

## 7. Execution Safeguards

- Read-only transactions
- Restricted database identity
- Five-second statement timeout
- Two-second lock timeout
- Maximum 200 returned result rows
- Controlled database connection pools

These safeguards limit, but do not eliminate,
resource exhaustion risks.

## 8. Conversation Isolation

All conversation operations are scoped to the
authenticated user.

Soft-deleted sessions are excluded from retrieval,
listing, renaming, and new query submission.

Deleted records remain in the database.

Previously started queries may complete their
history and audit records.

## 9. Audit Logging

Persisted query activity can record:

- User identifier
- Session identifier
- Query history identifier
- Query outcome
- Event severity
- Execution latency

This provides application-level activity traceability.

## 10. Verified Security Tests

| Suite | Passed |
|---|---:|
| SQL validator | 23/23 |
| Runtime database security | 16/16 |
| API security integration | 19/19 |
| Database privilege audit | 20/20 |

An additional 21 ambiguity detection tests passed.

Together, these suites produced a verified milestone
of 79 passing automated tests and 20 passing
database privilege checks.

## 11. Vulnerability Identified and Corrected

Integration testing identified a soft-delete issue
where conversation history remained accessible after
the conversation was deleted.

The repository queries were corrected to exclude
soft-deleted sessions.

Regression testing verified the corrected access
restrictions.

## 12. Secrets Management

Sensitive configuration is stored in environment
variables and local environment files.

Never commit:

- Database passwords
- JWT signing secrets
- Gemini API keys
- Authentication tokens
- Unredacted test failure logs

## 13. Production Security Requirements

Before exposing the system publicly:

- Enforce HTTPS.
- Enable Secure authentication cookies.
- Protect login and AI endpoints with rate limits.
- Restrict database network exposure.
- Configure trusted origins and proxy settings.
- Establish a secret rotation procedure.
- Review logging and data retention policies.
- Perform concurrency and deployment security tests.

## 14. Security Limitations

Passing the implemented security tests does not
prove the absence of vulnerabilities.

The current implementation requires additional
review for production rate limiting, CSRF coverage,
session revocation, concurrent operations, dependency
security, and resource exhaustion.

## References

- https://owasp.org/www-project-api-security/
- https://cheatsheetseries.owasp.org/
- https://www.postgresql.org/docs/17/ddl-priv.html
- https://github.com/tobymao/sqlglot
