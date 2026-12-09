
import argparse
import json
import math

from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from getpass import getpass
from pathlib import Path
from statistics import median
from time import perf_counter

import httpx


BASE_URL = "http://127.0.0.1:8000/api/v1"

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "test_cases.json"
RESULTS_DIR = BASE_DIR / "results"


# -----------------------------------------
# Result normalization
# -----------------------------------------

def normalize_value(value, numeric=False):
    if value is None:
        return None

    if numeric:
        number = Decimal(str(value))

        if not number.is_finite():
            raise ValueError("Non-finite numeric result")

        return number

    return str(value).strip()


def normalize_rows(rows, numeric_columns, width):
    normalized = []

    for row in rows:
        if len(row) != width:
            raise ValueError("Unexpected column count")

        normalized.append(
            tuple(
                normalize_value(
                    value,
                    index in numeric_columns,
                )
                for index, value in enumerate(row)
            )
        )

    return Counter(normalized)


def compare_results(case, actual_rows):
    expected = case["expected_rows"]
    numeric_columns = case["numeric_columns"]
    width = len(expected[0])

    try:
        return normalize_rows(
            expected,
            numeric_columns,
            width,
        ) == normalize_rows(
            actual_rows,
            numeric_columns,
            width,
        )

    except (ValueError, InvalidOperation, TypeError):
        return False


# -----------------------------------------
# Performance calculation
# -----------------------------------------

def percentile(values, percentage):
    if not values:
        return None

    ordered = sorted(values)

    index = max(
        0,
        math.ceil(len(ordered) * percentage / 100) - 1,
    )

    return round(ordered[index], 3)


# -----------------------------------------
# Verify test database
# -----------------------------------------

def verify_fixture(client):
    response = client.get("/dashboard/overview")
    response.raise_for_status()

    summary = response.json()["summary"]

    expected = {
        "total_revenue": "53800.00",
        "gross_profit": "11300.00",
        "total_orders": "4",
        "completed_orders": "2",
        "active_customers": "2",
        "units_sold": "6",
        "average_order_value": "26900.00",
    }

    for field, value in expected.items():
        if Decimal(str(summary[field])) != Decimal(value):
            raise RuntimeError(
                f"Fixture mismatch: {field}. "
                "Use the original queryintel test database."
            )

    print("Test database fixture verified.")


# -----------------------------------------
# API error extraction
# -----------------------------------------

def extract_error_detail(response):
    try:
        error_data = response.json()

        if not isinstance(error_data, dict):
            return "Unexpected API error response"

        detail = error_data.get(
            "detail",
            "Unknown service error",
        )

        if isinstance(detail, str):
            return detail

        return "API request validation failed"

    except ValueError:
        return "Non-JSON error response"


# -----------------------------------------
# Execute individual evaluation case
# -----------------------------------------

def evaluate_case(client, case):
    started = perf_counter()

    record = {
        "case_id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_rows": case["expected_rows"],
        "outcome": "incorrect",
    }

    try:
        response = client.post(
            "/query/ask",
            json={
                "question": case["question"],
            },
        )

        record["client_latency_ms"] = round(
            (perf_counter() - started) * 1000,
            3,
        )

        record["http_status"] = response.status_code

        # Handle unsuccessful API responses
        if response.status_code != 200:

            record["outcome"] = (
                "service_error"
                if (
                    response.status_code >= 500
                    or response.status_code in (
                        401, 402, 403, 404, 408, 429
                    )
                )
                else "incorrect"
            )

            record["error"] = (
                f"HTTP {response.status_code}"
            )

            record["error_detail"] = (
                extract_error_detail(response)
            )

            record["retry_after"] = (
                response.headers.get("Retry-After")
            )

            return record

        # Parse successful API response
        try:
            data = response.json()

        except ValueError:
            record["outcome"] = "service_error"
            record["error"] = "InvalidJSONResponse"
            record["error_detail"] = (
                "Backend returned an invalid JSON response."
            )

            return record

        if not isinstance(data, dict):
            record["outcome"] = "service_error"
            record["error"] = "InvalidResponseFormat"

            return record

        record.update({
            "model": data.get("model_name"),
            "generated_sql": data.get("sql"),
            "actual_rows": data.get("rows", []),
            "executed": data.get("executed", False),
            "response_status": data.get("status"),
            "ai_latency_ms": data.get("latency_ms", 0),
            "execution_time_ms": data.get(
                "execution_time_ms", 0
            ),
            "total_latency_ms": data.get(
                "total_latency_ms", 0
            ),
            "input_tokens": data.get("input_tokens", 0),
            "output_tokens": data.get("output_tokens", 0),
        })

        correct = (
            data.get("status") == "generated"
            and data.get("executed") is True
            and not data.get("truncated", False)
            and compare_results(
                case,
                data.get("rows", []),
            )
        )

        record["outcome"] = (
            "correct" if correct else "incorrect"
        )

        return record

    except httpx.RequestError as exc:

        record["outcome"] = "service_error"

        record["error"] = type(exc).__name__

        record["error_detail"] = str(exc)

        record["client_latency_ms"] = round(
            (perf_counter() - started) * 1000,
            3,
        )

        return record


# -----------------------------------------
# Generate evaluation summary
# -----------------------------------------

def build_summary(results, planned):

    correct = sum(
        item["outcome"] == "correct"
        for item in results
    )

    incorrect = sum(
        item["outcome"] == "incorrect"
        for item in results
    )

    service_errors = sum(
        item["outcome"] == "service_error"
        for item in results
    )

    evaluated = correct + incorrect

    executed = [
        item
        for item in results
        if item.get("executed")
    ]

    latencies = [
        item["total_latency_ms"]
        for item in executed
    ]

    return {
        "planned_cases": planned,
        "attempted_cases": len(results),
        "evaluated_cases": evaluated,
        "correct": correct,
        "incorrect": incorrect,
        "service_errors": service_errors,

        "not_attempted": planned - len(results),

        "execution_accuracy_percent": (
            round(correct / evaluated * 100, 2)
            if evaluated else None
        ),

        "end_to_end_success_percent": (
            round(correct / len(results) * 100, 2)
            if results else None
        ),

        "average_latency_ms": (
            round(sum(latencies) / len(latencies), 3)
            if latencies else None
        ),

        "p50_latency_ms": (
            round(median(latencies), 3)
            if latencies else None
        ),

        "p95_latency_ms": percentile(
            latencies,
            95,
        ),

        "latency_sample_count": len(latencies),

        "total_input_tokens": sum(
            item.get("input_tokens", 0)
            for item in results
        ),

        "total_output_tokens": sum(
            item.get("output_tokens", 0)
            for item in results
        ),
    }


# -----------------------------------------
# Save JSON evaluation report
# -----------------------------------------

def save_report(results, cases, offset):

    summary = build_summary(
        results,
        planned=len(cases),
    )

    report = {
        "project": "QueryIntel AI",
        "dataset": "deterministic_smoke_v1",
        "evaluated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "dataset_offset": offset,

        "summary": summary,
        "results": results,
    }

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    report_path = (
        RESULTS_DIR
        / f"evaluation_{timestamp}.json"
    )

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("=" * 50)
    print("EVALUATION SUMMARY")
    print("=" * 50)

    print(json.dumps(summary, indent=4))

    print(f"\nReport saved: {report_path}")


# -----------------------------------------
# Main evaluation program
# -----------------------------------------

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Maximum evaluation cases to run",
    )

    parser.add_argument(
        "--offset",
        type=int,
        default=0,
        help="Number of initial cases to skip",
    )

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be positive")

    if args.offset < 0:
        parser.error("--offset cannot be negative")

    all_cases = json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )

    cases = all_cases[
        args.offset:args.offset + args.limit
    ]

    if not cases:
        parser.error("No matching evaluation cases")

    print("\nQueryIntel AI — Evaluation Engine")
    print("=" * 50)

    print(f"Dataset offset: {args.offset}")
    print(f"Planned test cases: {len(cases)}")

    email = input("Account email: ").strip()

    password = getpass("Account password: ")

    results = []

    with httpx.Client(
        base_url=BASE_URL,
        timeout=90.0,
    ) as client:

        # Authenticate
        try:
            login = client.post(
                "/auth/login",
                json={
                    "email": email,
                    "password": password,
                },
            )

        except httpx.RequestError as exc:
            print(
                f"Unable to connect to backend: {exc}"
            )
            return

        finally:
            del password

        if login.status_code != 200:

            print(
                f"Authentication failed: "
                f"HTTP {login.status_code}"
            )

            print(extract_error_detail(login))

            return

        client.headers["Authorization"] = (
            "Bearer "
            + login.json()["access_token"]
        )

        # Verify ground-truth database
        try:
            verify_fixture(client)

        except (
            httpx.HTTPError,
            RuntimeError,
            ValueError,
            KeyError,
            InvalidOperation,
        ) as exc:

            print(f"Fixture verification failed: {exc}")
            return

        print("\nStarting evaluation...\n")

        try:
            for index, case in enumerate(
                cases,
                start=1,
            ):

                print(
                    f"[{index}/{len(cases)}] "
                    f"{case['id']}: "
                    f"{case['question']}"
                )

                result = evaluate_case(
                    client,
                    case,
                )

                results.append(result)

                print(
                    f"Result: "
                    f"{result['outcome'].upper()}"
                )

                print(
                    f"Latency: "
                    f"{result['client_latency_ms']} ms"
                )

                if result.get("error"):

                    print(
                        f"HTTP status: "
                        f"{result.get('http_status', 'N/A')}"
                    )

                    print(
                        f"Error: "
                        f"{result['error']}"
                    )

                    print(
                        f"Detail: "
                        f"{result.get('error_detail', 'Unavailable')}"
                    )

                if result.get("retry_after"):

                    print(
                        f"Retry-After: "
                        f"{result['retry_after']}"
                    )

                print()

                # Stop to preserve free-tier quota
                if result["outcome"] == "service_error":

                    print(
                        "Service error detected. "
                        "Stopping remaining API requests."
                    )

                    break

        except KeyboardInterrupt:

            print(
                "\nEvaluation interrupted. "
                "Saving completed results."
            )

    save_report(
        results,
        cases,
        args.offset,
    )


if __name__ == "__main__":
    main()
