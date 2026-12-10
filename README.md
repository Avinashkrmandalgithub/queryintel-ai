
# QueryIntel AI

### Intelligent, Ambiguity-Aware and Secure Text-to-SQL Analytics Engine

![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=white)
![Python](https://img.shields.io/badge/Language-Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Google_Gemini-4285F4?logo=google&logoColor=white)
![Docker](https://img.shields.io/badge/Infrastructure-Docker-2496ED?logo=docker&logoColor=white)

QueryIntel AI is a full-stack, AI-powered business analytics
platform that enables users to interact with relational databases
through natural language.

It converts business questions into PostgreSQL queries, resolves
metric ambiguity, validates generated SQL, executes queries through
a restricted database role, and presents results using interactive
charts and tables.

The system is designed around accuracy, security, transparency,
and measurable engineering performance.

---

## Problem Statement

Traditional business analytics requires knowledge of SQL,
database schemas, and reporting tools.

Conventional Text-to-SQL systems introduce additional challenges:

- Ambiguous business questions
- Incorrect business metric calculations
- Hallucinated database tables and columns
- Unauthorized database operations
- Sensitive data exposure
- Unreliable AI-generated queries
- Lack of measurable evaluation

QueryIntel AI addresses these challenges through schema grounding,
a semantic business layer, deterministic ambiguity detection,
multi-layer SQL security, and execution-based evaluation.

---

## Key Features

### AI-Powered Analytics

- Natural language to PostgreSQL query generation
- Google Gemini integration
- Structured AI responses
- Database schema grounding
- Business glossary and metric definitions
- Ambiguity detection and clarification
- Unsupported request handling

### Interactive Analytics Dashboard

- Revenue and gross profit overview
- Order and customer statistics
- Revenue trend visualization
- Product performance analysis
- Dynamic charts and result tables
- CSV result export
- Generated SQL inspection

### Conversation Management

- Persistent query history
- Multiple conversation sessions
- Conversation renaming
- Soft deletion
- User-specific conversation isolation

### Authentication and Security

- JWT-based authentication
- Argon2 password hashing
- HttpOnly cookie authentication
- Role-based authorization
- SQL AST validation using SQLGlot
- Restricted PostgreSQL database roles
- Read-only query execution
- Statement timeout and result limits
- Audit logging

### User Experience

- Responsive React interface
- Dark and light themes
- Profile management
- Interactive data visualization
- Loading states and error handling

---

## Example Workflow

**User question:**

> Which is our best-performing product?

**QueryIntel AI:**

> Should performance be measured by revenue,
> gross profit, or units sold?

**User selects:** Revenue

**Example generated SQL:**

```sql
SELECT
    product_name,
    SUM(revenue) AS total_revenue
FROM analytics.sales_facts
GROUP BY product_name
ORDER BY total_revenue DESC
LIMIT 10;
```

The generated SQL is validated before execution using a
restricted, read-only analytics database connection.

The results are displayed through charts and tables.

---

## System Architecture

```mermaid
flowchart TD
    U[Business User] --> F[React Frontend]
    F --> API[FastAPI Backend]
    API --> AUTH[Authentication and Authorization]
    AUTH --> CL[Ambiguity Detection]

    CL -->|Ambiguous| F
    CL -->|Resolved| AI[Gemini SQL Generator]

    SC[Cached Database Schema] --> AI
    GL[Business Glossary] --> AI

    AI -->|Generated SQL| SV[SQLGlot Validator]
    AI -->|Clarification or Unsupported| F

    SV -->|Validated SQL| EX[Secure Query Executor]
    SV -->|Rejected| API

    EX --> DB[(PostgreSQL Analytics Views)]
    DB --> EX
    EX --> API

    API --> HIST[(Conversation History and Audit Logs)]
    API --> F
```

QueryIntel AI follows a modular monolith architecture
with separated API, AI, repository, security, and service layers.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, JavaScript, Vite |
| Styling | Tailwind CSS |
| Visualization | Recharts |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| Database | PostgreSQL 17 |
| Database Driver | Psycopg |
| Connection Management | Psycopg Connection Pool |
| AI Provider | Google Gemini |
| SQL Validation | SQLGlot |
| Authentication | JWT, Argon2 |
| Testing | Pytest, HTTPX |
| Infrastructure | Docker Compose |
| Version Control | Git, GitHub |

---

## Database Design

The database is separated into three logical schemas.

| Schema | Purpose |
|---|---|
| commerce | Core e-commerce transactional data |
| analytics | Approved analytical views |
| app | Users, sessions, history and audit records |

### Commerce Entities

- Customers
- Categories
- Products
- Orders
- Order items
- Payments

### Analytics Views

| View | Data Grain |
|---|---|
| analytics.sales_facts | Completed order item |
| analytics.order_facts | Order |
| analytics.customer_dim | Customer |
| analytics.product_dim | Product |
| analytics.payment_facts | Successful payment |

The AI engine is restricted to approved analytics views
rather than unrestricted access to transactional tables.

### Supported Business Metrics

- Revenue
- Gross profit
- Gross profit margin
- Total orders
- Completed orders
- Average order value
- Units sold
- Active customers
- Cancellation rate
- Collected amount
- Payment success rate

Business calculations follow a centralized semantic glossary.

Currency: INR

Business timezone: Asia/Kolkata

---

## Security Architecture

QueryIntel AI uses a defense-in-depth approach.

1. Authentication and authorization
2. User-specific conversation ownership checks
3. Approved database schema grounding
4. SQL abstract syntax tree validation
5. Database-level privilege restrictions
6. Read-only transactions
7. Statement timeout and result limits
8. Query history and audit logging

### SQL Restrictions

The SQL execution layer is designed to reject:

- INSERT, UPDATE and DELETE operations
- DROP, ALTER and other DDL statements
- Multiple SQL statements
- Unauthorized tables and schemas
- Unapproved SQL functions
- SELECT INTO and row-locking statements
- Unrestricted wildcard queries

Only supported read-only analytical SQL is permitted.

### Database Roles

| Role | Responsibility |
|---|---|
| queryintel_admin | Database administration |
| queryintel_app | Application data operations |
| queryintel_ai_reader | Restricted analytics access |

The AI reader cannot access raw customer PII or
application authentication records through the restricted
schemas and approved views.

---

## Evaluation and Engineering Results

### Automated Testing

| Test Category | Verified Result |
|---|---:|
| SQL validator | 23/23 |
| Ambiguity detection | 21/21 |
| Runtime database security | 16/16 |
| API security integration | 19/19 |
| PostgreSQL privilege audit | 20/20 |

The completed security milestone achieved 79 passing
automated tests and 20 passing database privilege checks.

An additional schema-cache regression test was introduced
during performance optimization.

### AI Evaluation

| Metric | Result |
|---|---:|
| Unique smoke evaluation cases | 8 |
| Successfully evaluated cases | 8 |
| Correct execution results | 8 |
| Observed execution accuracy | 100% |

Evaluation compares executed database results against
predefined expected results rather than requiring an
exact SQL string match.

All eight cases eventually passed across multiple runs.
Earlier attempts encountered intermittent provider errors
and an application integration bug.

These results represent a small development smoke suite,
not a comprehensive independent accuracy benchmark.

### Database Benchmark

A separate synthetic benchmark database contains
266,361 generated records.

| Dataset Entity | Records |
|---|---:|
| Customers | 5,000 |
| Categories | 20 |
| Products | 500 |
| Orders | 50,000 |
| Order items | 150,000 |
| Payments | 60,841 |
| Total | 266,361 |

### Database Indexing Performance

Measured median execution times:

| Query | Before | After |
|---|---:|---:|
| Customer order history | 2.614 ms | 0.099 ms |
| Completed orders by date | 4.227 ms | 0.283 ms |
| Successful payments | 5.237 ms | 0.361 ms |
| Product sales analysis | 10.245 ms | 0.675 ms |

The best observed indexing improvement was approximately
26.4x under the local benchmark conditions.

These measurements represent database query execution,
not complete application response latency.

---

## Performance Optimization

Implemented optimizations include:

- Startup-time database schema caching
- Compact JSON prompt serialization
- Cached business glossary
- PostgreSQL connection pooling
- Indexed transactional tables
- Bounded Gemini retry configuration
- Restricted query execution time

### Preliminary AI Performance Observations

| Metric | Before Optimization | After Optimization |
|---|---:|---:|
| Successful samples | 6 | 2 |
| Average input tokens | 2,692 | 2,266 |
| Average backend latency | 4.181 s | 2.890 s |
| Observed p95 latency | 7.174 s | 3.979 s |

The measurements suggest lower input token usage.

However, different questions and small sample sizes
prevent a controlled performance comparison.

---

## Project Structure

```text
queryintel-ai/
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── security/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   └── package.json
├── database/
│   ├── generators/
│   ├── benchmarks/
│   ├── semantic/
│   └── SQL scripts
├── evaluation/
│   ├── test_cases.json
│   ├── run_evaluation.py
│   └── results/ (generated locally)
├── docs/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Local Development Setup

### Prerequisites

- Python
- Node.js and npm
- Docker Desktop
- Git
- Google Gemini API key

### 1. Environment Configuration

From the repository root:

```powershell
Copy-Item .env.example .env
```

Only perform this step if `.env` does not already exist.

Configure database credentials, application settings,
JWT secret, Gemini API key and model using `.env.example`
as the reference.

Never commit real credentials or API keys.

### 2. Start PostgreSQL

```powershell
docker compose up -d
```

For a fresh installation, the database schema, seed data,
application tables, views, roles, permissions and migrations
must also be initialized using the scripts in `database/`.

Configure the restricted database role passwords to match
the application environment.

Docker startup alone does not guarantee that every required
migration and permission has been applied.

### 3. Install Backend Dependencies

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r backend/requirements.txt
```

### 4. Start Backend

```powershell
python -m uvicorn app.main:app --app-dir backend --reload --reload-dir backend --host 127.0.0.1 --port 8000
```

Backend:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 5. Start Frontend

Open a separate terminal:

```powershell
cd frontend

npm install

npm run dev
```

Frontend:

http://127.0.0.1:5173

### 6. Verify Database Readiness

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
```

---

## Running Tests

From the repository root with the virtual environment active:

```powershell
$env:PYTHONPATH = "$PWD\backend"

python -m pytest backend/tests -v
```

### Live Security Integration Tests

Start the local backend and database before running:

```powershell
$env:RUN_SECURITY_TESTS = "1"

python -m pytest backend/tests -v --tb=short

Remove-Item Env:RUN_SECURITY_TESTS
```

Live integration tests create disposable test accounts
and conversations in the configured development database.

Do not run these tests against production user data.

### AI Evaluation

```powershell
python evaluation/run_evaluation.py --limit 1
```

Resume a particular section of the evaluation dataset:

```powershell
python evaluation/run_evaluation.py --offset 6 --limit 2
```

Evaluation reports are generated locally inside:

```text
evaluation/results/
```

Gemini API availability and rate limits may affect execution.

---

## API Overview

Base URL:

```text
/api/v1
```

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Service health |
| GET | /health/ready | Database readiness |
| POST | /auth/register | Register user |
| POST | /auth/login | Bearer token authentication |
| POST | /auth/browser-login | Cookie authentication |
| POST | /auth/logout | Browser logout |
| GET | /auth/me | Current user |
| PATCH | /auth/me | Update profile |
| GET | /dashboard/overview | Analytics dashboard |
| POST | /query/generate | Generate SQL |
| POST | /query/ask | Generate and execute SQL |
| GET | /sessions | List conversations |
| POST | /sessions | Create conversation |
| PATCH | /sessions/{id} | Rename conversation |
| DELETE | /sessions/{id} | Soft-delete conversation |
| GET | /sessions/{id}/history | Conversation history |
| POST | /sessions/{id}/ask | Execute conversational query |

Protected endpoints require authentication.

---

## Current Limitations

- Designed for a predefined e-commerce analytics domain.
- Supports a restricted subset of PostgreSQL analytical SQL.
- AI responses depend on external provider availability.
- Small development dataset used for initial AI evaluation.
- Ambiguity detection is partly rule-based.
- Soft-deleted conversations are retained in the database.
- Cached schema metadata requires a backend restart after
  schema changes.
- Production rate limiting and comprehensive deployment
  security require further verification.
- Persistent conversational history does not imply full
  multi-turn AI reasoning.

---

## Future Improvements

- Larger independent Text-to-SQL evaluation dataset
- Advanced semantic SQL validation
- Controlled performance and concurrency benchmarks
- Multi-turn conversational reasoning
- Provider-independent AI integration
- Production monitoring and observability

---

## Project Status

Core application implemented.

Security testing and initial AI evaluation completed.

Final regression verification, documentation, frontend
verification and deployment are in progress.

---

## Author

**Avinash Kr Mandal**

BCA Student | Software Developer

Interested in Full-Stack Engineering, AI Systems,
Database Engineering and Secure Software Architecture.

---

## References

- [React Documentation](https://react.dev/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Google Gemini API](https://ai.google.dev/gemini-api/docs)
- [SQLGlot](https://github.com/tobymao/sqlglot)
- [Pytest Documentation](https://docs.pytest.org/)
- [OWASP API Security](https://owasp.org/www-project-api-security/)
