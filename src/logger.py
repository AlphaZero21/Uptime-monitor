import csv
from pathlib import Path
from datetime import datetime

LOG_PATH = Path("data/logs.csv")
HEADERS = ["timestamp", "url", "ok", "status_code", "response_time_ms", "error"]

def log_result(url: str, ok: bool, status_code, response_time_ms: float, error: str | None):
    """
    Append one check result to data/logs.csv
    status_code can be an int or None.
    """
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    file_exists = LOG_PATH.exists()
    is_empty = file_exists and LOG_PATH.stat().st_size == 0

    with LOG_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)

        if (not file_exists) or is_empty:
            writer.writeheader()

        writer.writerow({
            "timestamp": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "url": url,
            "ok": ok,
            "status_code": "" if status_code is None else status_code,
            "response_time_ms": f"{response_time_ms:.0f}",
            "error": "" if not error else error
        })
