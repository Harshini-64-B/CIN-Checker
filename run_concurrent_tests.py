import csv
import json
import math
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATASET_SIZE = 5000
DATA_DIR = Path(__file__).parent / "test_data"
OUTPUT_FILE = Path(__file__).parent / (
    f"concurrent_test_{DATASET_SIZE}_"
    f"{time.strftime('%Y%m%d_%H%M%S')}.csv"
)

API_URL = "http://127.0.0.1:5000/api/validate"
TIMEOUT = 120

CONCURRENCY_LEVELS = (1, 5, 10, 20, 25, 50, 75, 100)

def load_dataset():
    csv_path = DATA_DIR / f"identifiers_{DATASET_SIZE}.csv"

    if not csv_path.exists():
        raise FileNotFoundError(
            f"{csv_path} not found. Run generate_test_datasets.py first."
        )

    with csv_path.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    identifiers = [row["identifier"] for row in rows]

    payload = json.dumps(
        {"identifiers": identifiers}
    ).encode("utf-8")

    return rows, payload

def send_request(payload, expected_rows):
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            status = response.status
            response_body = response.read()

    except urllib.error.HTTPError as error:
        status = error.code
        response_body = error.read()

    except Exception as error:
        elapsed_ms = (time.perf_counter() - start) * 1000

        return {
            "http_status": None,
            "response_time_ms": round(elapsed_ms, 3),
            "result_count": 0,
            "mismatches": 0,
            "errors": [str(error)]
        }

    elapsed_ms = (time.perf_counter() - start) * 1000

    errors = []
    mismatches = 0
    result_count = 0

    if status != 200:
        errors.append(f"HTTP status {status}")

    else:
        try:
            response_data = json.loads(response_body)
            results = response_data.get("results", [])

            if not isinstance(results, list):
                raise ValueError("API results field is not a list")

            result_count = len(results)

            if result_count != len(expected_rows):
                errors.append(
                    f"Result count mismatch: expected "
                    f"{len(expected_rows)}, got {result_count}"
                )

            for expected, actual in zip(expected_rows, results):
                validation = actual.get("validation", {})

                expected_valid = (
                    expected["expected_valid"].lower() == "true"
                )

                actual_valid = validation.get("is_valid")
                expected_type = expected["expected_entity_type"]
                actual_type = validation.get("entity_type")

                if actual_valid != expected_valid:
                    mismatches += 1

                if actual_type != expected_type:
                    mismatches += 1

            if mismatches:
                errors.append(
                    f"{mismatches} validation or entity-type mismatches"
                )

        except Exception as error:
            errors.append(f"Response processing error: {error}")

    return {
        "http_status": status,
        "response_time_ms": round(elapsed_ms, 3),
        "result_count": result_count,
        "mismatches": mismatches,
        "errors": errors
    }

def percentile(values, percentage):
    if not values:
        return 0

    ordered = sorted(values)
    index = math.ceil((percentage / 100) * len(ordered)) - 1

    return ordered[max(0, index)]

def run_concurrent_test(concurrency, rows, payload):
    print(f"\nRunning test with {concurrency} concurrent requests...")

    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [
            executor.submit(send_request, payload, rows)
            for _ in range(concurrency)
        ]

        results = [future.result() for future in futures]

    total_time = time.perf_counter() - start

    response_times = [
        result["response_time_ms"] for result in results
    ]

    successful_requests = sum(
        result["http_status"] == 200
        and result["result_count"] == len(rows)
        and result["mismatches"] == 0
        and not result["errors"]
        for result in results
    )

    failed_requests = concurrency - successful_requests

    total_results = sum(
        result["result_count"] for result in results
    )

    total_mismatches = sum(
        result["mismatches"] for result in results
    )

    total_errors = sum(
        len(result["errors"]) for result in results
    )

    report = {
        "concurrent_requests": concurrency,
        "identifiers_per_request": len(rows),
        "total_identifiers_submitted": concurrency * len(rows),
        "successful_requests": successful_requests,
        "failed_requests": failed_requests,
        "total_results_received": total_results,
        "total_mismatches": total_mismatches,
        "total_errors": total_errors,
        "total_time_seconds": round(total_time, 3),
        "average_response_time_ms": round(
            sum(response_times) / len(response_times), 3
        ),
        "minimum_response_time_ms": round(min(response_times), 3),
        "maximum_response_time_ms": round(max(response_times), 3),
        "p95_response_time_ms": round(
            percentile(response_times, 95), 3
        ),
        "requests_per_second": round(
            concurrency / total_time, 3
        ) if total_time else 0,
        "identifiers_per_second": round(
            total_results / total_time, 3
        ) if total_time else 0
    }

    print(
        f"Successful requests: {successful_requests}/{concurrency}"
    )
    print(
        f"Average response time: "
        f"{report['average_response_time_ms']} ms"
    )
    print(
        f"P95 response time: {report['p95_response_time_ms']} ms"
    )
    print(f"Total errors: {total_errors}")

    return report

def main():
    rows, payload = load_dataset()

    reports = []

    for concurrency in CONCURRENCY_LEVELS:
        report = run_concurrent_test(
            concurrency,
            rows,
            payload
        )
        reports.append(report)

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=reports[0].keys()
        )
        writer.writeheader()
        writer.writerows(reports)

    print(f"\nDetailed report saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
