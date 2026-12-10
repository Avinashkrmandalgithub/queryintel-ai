
# QueryIntel AI — Database Design

## 1. Database Overview

Database engine: PostgreSQL 17

Database architecture: Relational database with a
dedicated analytical semantic layer.

Currency: INR

Business timezone: Asia/Kolkata

## 2. Schema Organization

| Schema | Purpose |
|---|---|
| commerce | Transactional business records |
| analytics | Controlled analytical views |
| app | Application and authentication records |

## 3. Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ PRODUCTS : contains
    ORDERS ||--o{ ORDER_ITEMS : includes
    PRODUCTS ||--o{ ORDER_ITEMS : referenced_by
    ORDERS ||--o{ PAYMENTS : receives

    USERS ||--o{ QUERY_SESSIONS : owns
    QUERY_SESSIONS ||--o{ QUERY_HISTORY : contains
    USERS o|--o{ AUDIT_LOGS : generates

    EVALUATION_RUNS ||--o{ EVALUATION_RESULTS : contains
```

## 4. Commerce Tables

### customers

Stores customer identities and geographical information.

### categories

Stores product category information.

### products

Stores product identifiers, categories, selling prices,
cost prices, and availability status.

### orders

Stores order identifiers, customer relationships,
order dates, and order statuses.

### order_items

Stores products purchased in each order, quantities,
historical transaction prices, unit costs, and discounts.

### payments

Stores payment attempts, transaction references,
payment methods, amounts, statuses, and payment dates.

## 5. Analytics Views

| View | Grain | Purpose |
|---|---|---|
| sales_facts | Completed order item | Revenue and product analytics |
| order_facts | Order | Order-level analytics |
| customer_dim | Customer | Customer segmentation |
| product_dim | Product | Product and category analysis |
| payment_facts | Successful payment | Payment collection analytics |

The AI reader is granted access to these approved views
rather than the underlying transactional tables.

## 6. Semantic Business Layer

The business glossary is stored in:

database/semantic/business_glossary.json

It defines business terminology, approved views,
metric calculations, aliases, and ambiguity rules.

### Metric Definitions

| Metric | Definition |
|---|---|
| Gross sales | Quantity multiplied by historical unit price |
| Revenue | Completed gross sales minus discounts |
| Cost of goods sold | Completed quantity multiplied by unit cost |
| Gross profit | Revenue minus cost of goods sold |
| Gross profit margin | Gross profit divided by revenue |
| Total orders | Orders across all statuses |
| Completed orders | Orders with completed status |
| Average order value | Average completed order value |
| Active customers | Distinct customers with completed orders |
| Units sold | Completed order item quantities |
| Cancellation rate | Cancelled orders divided by total orders |
| Collected amount | Successful payment amounts |
| Payment success rate | Successful payments divided by payment attempts |

Percentage-based metrics are expressed as percentages
when requested.

Gross profit is not equivalent to net profit.

## 7. Application Tables

| Table | Responsibility |
|---|---|
| users | Account and authentication information |
| query_sessions | User-owned conversations |
| query_history | Questions, SQL, results and execution metadata |
| audit_logs | Query activity and security events |
| evaluation_runs | Evaluation run metadata |
| evaluation_results | Individual evaluation case records |

The current evaluation runner exports reports as
local JSON files.

## 8. Database Security

Three database roles separate responsibilities:

- queryintel_admin: database administration
- queryintel_app: application data operations
- queryintel_ai_reader: approved analytical read access

The analytics role is configured with restricted
privileges and read-only transaction defaults.

## 9. Indexing Strategy

Custom indexes support frequently accessed columns,
foreign-key relationships, date filtering, order
status filtering, and successful payment queries.

Eight custom indexes were evaluated using a separate
synthetic benchmark database.

## 10. Benchmark Dataset

| Entity | Records |
|---|---:|
| Customers | 5,000 |
| Categories | 20 |
| Products | 500 |
| Orders | 50,000 |
| Order items | 150,000 |
| Payments | 60,841 |
| Total | 266,361 |

The benchmark dataset is synthetic and separate from
the deterministic development fixture.

## 11. Measured Indexing Performance

| Query | Before | After |
|---|---:|---:|
| Customer order history | 2.614 ms | 0.099 ms |
| Completed orders by date | 4.227 ms | 0.283 ms |
| Successful payments | 5.237 ms | 0.361 ms |
| Product sales analysis | 10.245 ms | 0.675 ms |

The maximum observed median query speedup was 26.4x.

These are local database execution measurements,
not end-to-end AI response times.

## 12. Data Integrity

Database integrity is maintained using:

- Primary keys
- Foreign keys
- Unique constraints
- Check constraints
- Transactional operations
- Restricted database roles

## 13. Current Limitations

The database represents a controlled e-commerce domain.

Inventory, refunds, taxes, shipping costs, operating
expenses, and net profit are outside the current
analytical model.

## References

- https://www.postgresql.org/docs/17/
- https://www.postgresql.org/docs/17/indexes.html
- https://www.postgresql.org/docs/17/ddl-constraints.html
