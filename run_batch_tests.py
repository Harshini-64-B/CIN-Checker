import csv
import time
import tracemalloc
from pathlib import Path

from app import app

try:
    import psutil
    PROCESS = psutil.Process()
except ImportError:
    PROCESS = None

DATA_DIR = Path(__file__).parent / "test_data"
OUTPUT_FILE = Path(__file__).parent / "batch_test_results.csv"


def run_one_batch(client, csv_path):
    with csv_path.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    identifiers = [row["identifier"] for row in rows]

    rss_before_mb = (
        PROCESS.memory_info().rss / (1024 * 1024) if PROCESS else None
    )

    tracemalloc.start()
    baseline_current, _ = tracemalloc.get_traced_memory()
    tracemalloc.reset_peak()

    start = time.perf_counter()
    response = client.post("/api/validate", json={"identifiers": identifiers})
    elapsed_ms = (time.perf_counter() - start) * 1000

    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    rss_after_mb = (
        PROCESS.memory_info().rss / (1024 * 1024) if PROCESS else None
    )

    errors = []
    if response.status_code != 200:
        errors.append(f"HTTP status {response.status_code}")
        results = []
    else:
        payload = response.get_json(silent=True)
        results = payload.get("results", []) if isinstance(payload, dict) else []
        if len(results) != len(rows):
            errors.append(
                f"Result count mismatch: expected {len(rows)}, got {len(results)}"
            )

    valid_count = 0
    invalid_count = 0
    validity_mismatches = 0
    entity_type_mismatches = 0

    for expected, actual in zip(rows, results):
        validation = actual.get("validation", {})
        actual_valid = validation.get("is_valid")
        expected_valid = expected["expected_valid"].lower() == "true"
        actual_type = validation.get("entity_type")
        expected_type = expected["expected_entity_type"]

        if actual_valid is True:
            valid_count += 1
        else:
            invalid_count += 1

        if actual_valid != expected_valid:
            validity_mismatches += 1
            errors.append(
                f"Validity mismatch for {expected['identifier']!r}: "
                f"expected {expected_valid}, got {actual_valid}"
            )

        if actual_type != expected_type:
            entity_type_mismatches += 1
            errors.append(
                f"Entity-type mismatch for {expected['identifier']!r}: "
                f"expected {expected_type}, got {actual_type}"
            )

    return {
        "dataset": csv_path.name,
        "input_count": len(rows),
        "http_status": response.status_code,
        "response_time_ms": round(elapsed_ms, 3),
        "valid_results": valid_count,
        "invalid_results": invalid_count,
        "validity_mismatches": validity_mismatches,
        "entity_type_mismatches": entity_type_mismatches,
        "traced_peak_memory_mb": round(
            max(0, peak_bytes - baseline_current) / (1024 * 1024), 3
        ),
        "traced_current_memory_mb": round(
            max(0, current_bytes - baseline_current) / (1024 * 1024), 3
        ),
        "process_rss_before_mb": round(rss_before_mb, 3) if rss_before_mb is not None else "install psutil",
        "process_rss_after_mb": round(rss_after_mb, 3) if rss_after_mb is not None else "install psutil",
        "error_count": len(errors),
        "errors": " | ".join(errors[:10])
    }

def main():
    app.config["TESTING"] = True
    client = app.test_client()

    reports = []
    for size in (500, 1000, 2000, 5000):
        path = DATA_DIR / f"identifiers_{size}.csv"
        if not path.exists():
            raise FileNotFoundError(
                f"{path} not found. Run generate_test_datasets.py first."
            )

        report = run_one_batch(client, path)
        reports.append(report)

        print(
            f"{report['dataset']}: "
            f"{report['response_time_ms']} ms; "
            f"traced peak memory {report['traced_peak_memory_mb']} MB; "
            f"errors {report['error_count']}"
        )

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=reports[0].keys())
        writer.writeheader()
        writer.writerows(reports)

    print(f"\nDetailed report saved to: {OUTPUT_FILE}")
    if PROCESS is None:
        print("For process RSS measurements, install psutil: python -m pip install psutil")

if __name__ == "__main__":
    main()
