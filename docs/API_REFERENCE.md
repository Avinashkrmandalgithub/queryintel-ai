
# QueryIntel AI — API Reference

## 1. Overview

Local base URL:

http://127.0.0.1:8000/api/v1

Interactive API documentation:

http://127.0.0.1:8000/docs

The generated OpenAPI specification is the authoritative
reference for request and response schemas.

## 2. Authentication

Protected endpoints support Bearer authentication.

```http
Authorization: Bearer <access_token>
```

Browser authentication uses an HttpOnly cookie and
the application header:

```http
X-QueryIntel-Client: browser
```

## 3. Health Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Service health |
| GET | /health/ready | Database connection readiness |

## 4. Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /auth/register | Create account |
| POST | /auth/login | Obtain Bearer token |
| POST | /auth/browser-login | Browser cookie login |
| POST | /auth/logout | Clear browser authentication cookie |
| GET | /auth/me | Retrieve current user |
| PATCH | /auth/me | Update user profile |
| GET | /auth/admin-check | Check admin authorization |

### Registration Request

```json
{
    "name": "Demo Analyst",
    "email": "demo@example.com",
    "password": "<strong-password>"
}
```

### Login Request

```json
{
    "email": "demo@example.com",
    "password": "<strong-password>"
}
```

### Example Token Response

```json
{
    "access_token": "<jwt-token>",
    "token_type": "bearer",
    "expires_in": 1800
}
```

Token expiration is configurable.

### Update Profile

PATCH /auth/me

```json
{
    "name": "Updated Analyst"
}
```

## 5. Analytics Dashboard

GET /dashboard/overview

Returns:

- Revenue
- Gross profit
- Total and completed orders
- Active customers
- Average order value
- Units sold
- Revenue trends
- Top-performing products

## 6. AI Query Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /query/generate | Generate SQL |
| POST | /query/ask | Generate and securely execute SQL |

### Query Request

```json
{
    "question": "What is our total revenue?"
}
```

### Example Query Response

```json
{
    "status": "generated",
    "sql": "SELECT SUM(revenue) FROM analytics.sales_facts LIMIT 201",
    "explanation": "Calculates total completed order revenue.",
    "clarification_question": null,
    "options": [],
    "chart_type": "metric",
    "executed": true,
    "columns": ["sum"],
    "rows": [["53800.00"]],
    "row_count": 1,
    "truncated": false
}
```

This is an illustrative abbreviated response.
Actual SQL and execution metadata may vary.

Additional response fields include model name,
token counts, generation latency, execution time,
and total backend latency.

### Clarification Request

```json
{
    "question": "Which is our best-performing product?"
}
```

### Example Clarification Response

```json
{
    "status": "clarification_required",
    "sql": null,
    "explanation": "The requested metric is ambiguous.",
    "clarification_question": "Should performance be measured by revenue, gross profit, or units sold?",
    "options": [
        "revenue",
        "gross_profit",
        "units_sold"
    ],
    "chart_type": "table",
    "executed": false
}
```

### Resolve Clarification

```json
{
    "question": "Which is our best-performing product?",
    "selected_metric": "revenue"
}
```

The selected metric must match the applicable
deterministic clarification options.

## 7. Conversation Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /sessions | Create conversation |
| GET | /sessions | List active conversations |
| PATCH | /sessions/{id} | Rename conversation |
| DELETE | /sessions/{id} | Soft-delete conversation |
| GET | /sessions/{id}/history | Retrieve query history |
| POST | /sessions/{id}/ask | Execute and persist query |

### Create Conversation

```json
{
    "title": "Sales Analysis"
}
```

### Rename Conversation

```json
{
    "title": "Monthly Revenue Analysis"
}
```

### Ask Within Conversation

```json
{
    "question": "Show revenue by product"
}
```

Session query responses include the session ID
and query history ID.

## 8. Pagination

List and history endpoints support:

- limit
- offset

Example:

GET /sessions?limit=50&offset=0

## 9. HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Resource successfully deleted |
| 401 | Authentication required or invalid |
| 403 | Access forbidden |
| 404 | Resource inaccessible or unavailable |
| 422 | Invalid input or rejected query |
| 429 | AI provider rate limit |
| 502 | AI generation failure |
| 503 | Temporary service unavailability |
| 504 | Database execution timeout |

## 10. API Conventions

- JSON request and response bodies
- UUID conversation identifiers
- ISO-formatted date and time values
- Decimal values may be serialized as strings
- Authenticated access to analytics and conversations
- Controlled error messages

## References

- https://fastapi.tiangolo.com/
- https://spec.openapis.org/oas/latest.html
