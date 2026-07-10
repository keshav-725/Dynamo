import json
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")


def load_report():
    """Load and parse the generated report."""
    assert REPORT_PATH.exists(), "report.json was not created at /app/report.json"
    with REPORT_PATH.open() as f:
        return json.load(f)


def expected_summary():
    """Recompute the expected summary directly from the access log.

    This intentionally derives the expected output from the input data rather
    than relying on the reference solution, ensuring the verifier independently
    validates correctness.
    """
    paths = Counter()
    unique_ips = set()
    total_requests = 0

    for line in LOG_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue

        total_requests += 1

        parts = line.split()
        unique_ips.add(parts[0])

        request = line.split('"')[1]
        path = request.split()[1]
        paths[path] += 1

    return {
        "total_requests": total_requests,
        "unique_ips": len(unique_ips),
        "top_path": paths.most_common(1)[0][0],
    }


def test_report_exists():
    """Write the report to /app/report.json."""
    assert REPORT_PATH.exists(), "report.json was not created"


def test_report_is_valid_json():
    """The report must be valid JSON."""
    report = load_report()
    assert isinstance(report, dict), "report.json must contain a JSON object"


def test_report_has_required_keys():
    """The report contains all required fields."""
    report = load_report()

    expected_keys = {
        "total_requests",
        "unique_ips",
        "top_path",
    }

    assert expected_keys.issubset(report.keys()), (
        f"Missing keys: {expected_keys - set(report.keys())}"
    )


def test_total_requests():
    """Count the total number of requests."""
    report = load_report()
    expected = expected_summary()

    assert report["total_requests"] == expected["total_requests"], (
        f"Expected total_requests={expected['total_requests']}, "
        f"got {report['total_requests']}"
    )


def test_unique_ips():
    """Count the number of unique client IP addresses."""
    report = load_report()
    expected = expected_summary()

    assert report["unique_ips"] == expected["unique_ips"], (
        f"Expected unique_ips={expected['unique_ips']}, "
        f"got {report['unique_ips']}"
    )


def test_top_path():
    """Determine the most frequently requested path."""
    report = load_report()
    expected = expected_summary()

    assert report["top_path"] == expected["top_path"], (
        f"Expected top_path='{expected['top_path']}', "
        f"got '{report['top_path']}'"
    )