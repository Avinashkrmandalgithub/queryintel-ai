# QueryIntel AI

### Ask Naturally. Query Intelligently.

QueryIntel AI is an intelligent, ambiguity-aware and secure Text-to-SQL analytics engine designed to enable users to interact with relational databases using natural language.

## Problem Statement

Traditional database analytics requires knowledge of SQL. AI-generated SQL can introduce ambiguity, inaccurate results, unauthorized operations and performance issues.

QueryIntel AI aims to address these challenges through a controlled and measurable AI query execution pipeline.

## Planned Features

- Natural language to SQL generation
- Intelligent clarification engine
- Schema-aware query generation
- Business semantic layer
- Structural SQL validation
- Secure read-only execution
- Automatic data visualization
- Query history and audit logging
- Automated AI evaluation
- Latency and cost monitoring

## Planned Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, JavaScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| AI Integration | LLM API |
| SQL Validation | SQLGlot |
| Testing | Pytest |
| Containerization | Docker |
| CI/CD | GitHub Actions |

## Project Status

Under active development. Features listed above are planned and will be implemented incrementally.


## Database Performance Benchmark

QueryIntel AI was benchmarked using PostgreSQL 17
with 266,361 synthetic business records.

### Dataset

| Entity | Records |
|---|---:|
| Customers | 5,000 |
| Categories | 20 |
| Products | 500 |
| Orders | 50,000 |
| Order Items | 150,000 |
| Payment Transactions | 60,841 |
| Total | 266,361 |

### Index Optimization Results

| Query | Before | After |
|---|---:|---:|
| Customer Order History | 2.614 ms | 0.099 ms |
| Completed Orders by Date | 4.227 ms | 0.283 ms |
| Successful Payment Collection | 5.237 ms | 0.361 ms |
| Product Sales Lookup | 10.245 ms | 0.675 ms |

### Key Achievements

- Up to 96.21% reduction in median execution time.
- Up to 26.40x query execution speedup.
- Sub-millisecond execution for all four benchmark queries.
- Eight custom B-tree, composite and partial indexes.
- Reproducible synthetic data generation.

### Benchmark Methodology

- PostgreSQL 17 running inside Docker.
- Identical datasets before and after indexing.
- Two warm-up runs per query.
- Seven measured runs per query.
- Median execution time comparison.
- EXPLAIN ANALYZE with buffer statistics.

These results represent a local database benchmark,
not end-to-end AI application latency or production
concurrency performance.

## Author

Avinash Kr Mandal
