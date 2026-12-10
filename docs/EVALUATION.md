
# QueryIntel AI — Evaluation Report

## 1. Objective

Evaluate the accuracy, reliability, security, and
performance of the Text-to-SQL analytics pipeline.

## 2. Evaluation Methodology

The evaluation engine:

1. Authenticates with the application API.
2. Verifies the deterministic database fixture.
3. Submits natural language questions.
4. Generates and validates SQL.
5. Executes SQL through a restricted database role.
6. Compares actual results against expected results.
7. Records execution latency and reported token usage.
8. Generates structured JSON evaluation reports.

Numeric values are normalized using Python Decimal.

Unordered rows are compared using duplicate-aware
multiset comparison.

## 3. Smoke Evaluation Dataset

| ID | Category | Expected Result | Final Outcome |
|---|---|---|---|
| TC001 | Revenue | 53800 | Correct |
| TC002 | Gross profit | 11300 | Correct |
| TC003 | Order count | 4 | Correct |
| TC004 | Product revenue | 3 product rows | Correct |
| TC005 | Average order value | 26900 | Correct |
| TC006 | Cancellation rate | 25% | Correct |
| TC007 | Active customers | 2 | Correct |
| TC008 | Units sold | 6 | Correct |

## 4. Evaluation Metrics

Execution Accuracy:

Correct evaluated cases / Evaluated cases × 100

End-to-End Success:

Correct responses / Attempted cases × 100

Evaluation Coverage:

Successfully evaluated unique cases / Total cases × 100

Service errors are recorded separately and must not be
silently removed from reliability reporting.

## 5. Observed Results

All eight unique smoke evaluation cases eventually
returned correct execution results.

- Unique-case coverage: 100%
- Correct successfully evaluated cases: 8/8
- Observed execution accuracy: 100%

These results were collected across multiple runs.

Earlier attempts included intermittent HTTP 503 responses
from the AI integration.

An HTTP 500 caused by an undefined schema variable was
also identified and corrected.

Consequently, the final unique-case accuracy must not
be interpreted as a 100% first-attempt success rate.

## 6. Security Testing

| Category | Passed |
|---|---:|
| SQL validator | 23/23 |
| Ambiguity detection | 21/21 |
| Database runtime security | 16/16 |
| API security | 19/19 |
| PostgreSQL privilege audit | 20/20 |

Verified security milestone:

79 automated tests and 20 database privilege checks.

## 7. Performance Measurements

| Metric | Baseline | Optimized |
|---|---:|---:|
| Successful samples | 6 | 2 |
| Average input tokens | 2691.83 | 2265.50 |
| Average backend latency | 4181 ms | 2889.716 ms |
| P95 backend latency | 7174.4 ms | 3978.657 ms |

Observed input token reduction: approximately 15.84%.

The baseline and optimized groups contain different
questions. These observations are preliminary and do not
establish a causal performance improvement.

## 8. Benchmark Database

The separate synthetic benchmark database contains
266,361 records.

Indexing produced a maximum observed median query
speedup of approximately 26.4x.

## 9. Reproducibility

Evaluation command:

```powershell
python evaluation/run_evaluation.py --limit 1
```

The evaluation engine saves JSON reports to:

evaluation/results/

Provider failures, database state, model configuration,
and execution environment may affect reproducibility.

## 10. Limitations

- Small smoke evaluation dataset.
- No independent held-out benchmark completed.
- Different questions used in optimization comparisons.
- Limited latency sample size.
- Intermittent external AI service availability.
- No comprehensive concurrency or load benchmark.
- Token usage may not include failed provider attempts.

The results demonstrate initial functional correctness,
not a guarantee of production-level reliability.
