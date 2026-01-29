import time
import requests
from src.logger import log_result


def classify_error(exc: Exception) -> str:
    if isinstance(exc, requests.exceptions.Timeout):
        return "timeout"
    if isinstance(exc, requests.exceptions.ConnectionError):
        return "connection"
    if isinstance(exc, requests.exceptions.SSLError):
        return "ssl"
    return "request_error"


def check_website(url: str, timeout: int = 5, retries: int = 2, backoff_sec: float = 0.5) -> dict:
    """
    Returns a dict with result info and logs ONE final result to CSV.
    """
    last_error: str | None = None
    last_status: int | None = None
    last_elapsed_ms: float = 0.0

    attempts = 1 + max(0, retries)

    for attempt in range(1, attempts + 1):
        start_time = time.perf_counter()

        try:
            response = requests.get(url, timeout=timeout)
            last_elapsed_ms = (time.perf_counter() - start_time) * 1000
            last_status = response.status_code

            ok = response.status_code < 400

            if ok:
                print(f"[UP]   {url} - {last_elapsed_ms:.0f} ms (attempt {attempt}/{attempts})")
                log_result(url=url, ok=True, status_code=last_status, response_time_ms=last_elapsed_ms, error=None)
                return {
                    "url": url,
                    "ok": True,
                    "status_code": last_status,
                    "response_time_ms": last_elapsed_ms,
                    "error": None,
                }

            # HTTP error (responded but error)
            reason = f"http_error_{last_status}"
            print(f"[DOWN] {url} - status {last_status} ({last_elapsed_ms:.0f} ms) [{reason}] (attempt {attempt}/{attempts})")

            # don't retry 4xx
            last_error = reason
            if 400 <= last_status < 500:
                break

        except requests.exceptions.RequestException as e:
            last_elapsed_ms = (time.perf_counter() - start_time) * 1000
            reason = classify_error(e)
            last_error = f"{reason}: {e}"
            print(f"[DOWN] {url} - error ({last_elapsed_ms:.0f} ms) [{reason}] (attempt {attempt}/{attempts})")

        if attempt < attempts:
            time.sleep(backoff_sec * attempt)

    # Final failure after retries (log once)
    log_result(
        url=url,
        ok=False,
        status_code=last_status,
        response_time_ms=last_elapsed_ms,
        error=last_error
    )

    return {
        "url": url,
        "ok": False,
        "status_code": last_status,
        "response_time_ms": last_elapsed_ms,
        "error": last_error,
    }
