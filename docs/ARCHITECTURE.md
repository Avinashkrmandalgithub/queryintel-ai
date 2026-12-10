
# QueryIntel AI — System Architecture

## 1. Overview

QueryIntel AI follows a modular monolith architecture
that separates presentation, application logic, AI
generation, security, and database operations.

The system converts natural language business questions
into validated PostgreSQL analytical queries.

## 2. High-Level Architecture

```mermaid
flowchart TB
    USER[Business User] --> UI[React Frontend]

    UI --> API[FastAPI REST API]

    API --> AUTH[Authentication and Authorization]
    AUTH --> ROUTES[Application Routes]

    ROUTES --> DASH[Dashboard Service]
    ROUTES --> SESSION[Conversation Management]
    ROUTES --> QUERY[AI Query Engine]

    QUERY --> CLARIFY[Ambiguity Detection]
    CLARIFY --> GEN[SQL Generator]

    SCHEMA[Cached Schema Metadata] --> GEN
    GLOSSARY[Business Glossary] --> GEN

    GEN <--> GEMINI[Google Gemini API]

    GEN --> VALIDATOR[SQLGlot AST Validator]
    VALIDATOR --> EXECUTOR[Secure Query Executor]

    DASH --> READER[Analytics Connection Pool]
    EXECUTOR --> READER

    SESSION --> APPPOOL[Application Connection Pool]

    READER --> ANALYTICS[(Analytics Views)]
    APPPOOL --> APPDB[(Application Schema)]

    ANALYTICS --> COMMERCE[(Commerce Schema)]
```

## 3. Architecture Layers

### Presentation Layer

React and JavaScript provide the application interface.

Responsibilities:

- Authentication forms
- Analytics dashboard
- AI conversation interface
- Interactive charts and tables
- Conversation management
- CSV export
- Theme and profile settings

### API Layer

FastAPI exposes REST endpoints under /api/v1.

Responsibilities:

- Request validation
- Authentication enforcement
- Authorization checks
- Error handling
- Response serialization

### AI Layer

The AI layer converts business questions into SQL
using Google Gemini.

It includes:

- Deterministic ambiguity detection
- Business glossary
- Cached database schema
- Structured prompt generation
- Structured AI response validation
- Bounded provider retries

### Security Layer

The security layer validates generated SQL before
database execution.

It uses SQLGlot abstract syntax tree inspection,
approved views, restricted SQL operations, database
permissions, and read-only transactions.

### Repository Layer

Repositories manage application database operations.

Responsibilities:

- User management
- Conversation creation and retrieval
- Query history persistence
- Soft deletion
- Audit event creation

### Database Layer

PostgreSQL stores transactional data and application
records while exposing approved analytical views.

Separate connection pools enforce different database
access responsibilities.

## 4. Question-to-Answer Lifecycle

```mermaid
sequenceDiagram
    actor User
    participant UI as React
    participant API as FastAPI
    participant AI as AI Engine
    participant G as Gemini
    participant V as SQL Validator
    participant DB as PostgreSQL

    User->>UI: Enter business question
    UI->>API: Authenticated request
    API->>AI: Analyze question

    alt Ambiguous metric
        AI-->>API: Clarification required
        API-->>UI: Clarification options
    else Resolved question
        AI->>G: Schema-grounded prompt
        G-->>AI: Structured SQL response
        AI->>V: Validate generated SQL

        alt Valid SQL
            V->>DB: Secure read-only execution
            DB-->>API: Query results
            API-->>UI: Results and metadata
        else Rejected SQL
            V-->>API: Security validation failure
            API-->>UI: Controlled error
        end
    end
```

## 5. Schema Caching

Database schema metadata is loaded during application
startup and retained in application state.

Benefits:

- Avoids repeated schema metadata retrieval.
- Reduces unnecessary database operations.
- Maintains consistent schema context.

The backend must be restarted after schema changes.

Actual business records and query results are not
cached by this mechanism.

## 6. Error Handling

| Condition | Response |
|---|---|
| Authentication failure | HTTP 401 |
| Authorization failure | HTTP 403 |
| Inaccessible conversation | HTTP 404 |
| Invalid input or rejected SQL | HTTP 422 |
| Provider rate limit | HTTP 429 |
| AI response failure | HTTP 502 |
| Temporary service failure | HTTP 503 |
| Database execution timeout | HTTP 504 |

## 7. Performance Design

- PostgreSQL connection pooling
- Indexed transactional tables
- Cached business glossary
- Startup-time schema caching
- Compact JSON prompt serialization
- Bounded AI provider retry configuration
- Maximum result size enforcement

## 8. Architectural Trade-Offs

A modular monolith was selected to reduce infrastructure
complexity while maintaining separation of concerns.

A predefined analytics domain improves business
consistency but limits general-purpose database support.

Strict SQL validation improves security but restricts
the range of supported analytical queries.

## 9. Future Architecture Improvements

- Provider-independent AI abstraction
- Advanced semantic SQL validation
- Multi-turn conversational reasoning
- Distributed rate limiting
- Application monitoring
- Load and concurrency testing
