import argparse
from pathlib import Path

from src.checker import check_website
from src.config import URLS as DEFAULT_URLS, TIMEOUT as DEFAULT_TIMEOUT


PROJECT_ROOT = Path(__file__).resolve().parents[1]  # .../Monitoring Project


def load_urls_from_file(path_str: str) -> list[str]:
    # Allow relative paths like "data/sites.txt" no matter where you run from
    path = Path(path_str)
    if not path.is_absolute():
        path = (PROJECT_ROOT / path).resolve()

    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    urls: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        urls.append(line)

    return urls


def parse_args():
    p = argparse.ArgumentParser(
        description="Simple uptime + latency monitor (prints results and logs to CSV)."
    )
    p.add_argument("--urls", nargs="+", help="Space-separated URLs. Example: --urls https://a.com https://b.com")
    p.add_argument("--config", help="Text file with one URL per line. Lines starting with # are ignored.")
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help=f"Timeout seconds (default {DEFAULT_TIMEOUT})")
    p.add_argument("--retries", type=int, default=2, help="Number of retries on failure (default 2).")

    return p.parse_args()


def main():
    args = parse_args()

    if args.config:
        urls = load_urls_from_file(args.config)
        print(f"Loaded {len(urls)} URLs from config: {args.config}")
    elif args.urls:
        urls = args.urls
        print(f"Loaded {len(urls)} URLs from --urls")
    else:
        urls = DEFAULT_URLS
        print(f"Loaded {len(urls)} URLs from src/config.py defaults")

    if not urls:
        print("Config loaded but contained 0 URLs. Check data/sites.txt (must be one URL per line).")
        return

    print(f"\nChecking {len(urls)} websites...\n")

    results = []

    for url in urls:
        result = check_website(url, timeout=args.timeout, retries=args.retries)
        results.append(result)

    up = [r for r in results if r["ok"]]
    down = [r for r in results if not r["ok"]]

    print(f"\nDone. UP: {len(up)}/{len(results)}")

    if up:
        avg_ms = sum(r["response_time_ms"] for r in up) / len(up)
        fastest = min(up, key=lambda r: r["response_time_ms"])
        slowest = max(up, key=lambda r: r["response_time_ms"])

        print("\nLatency (successful only):")
        print(f"- Average: {avg_ms:.0f} ms")
        print(f"- Fastest: {fastest['url']} ({fastest['response_time_ms']:.0f} ms)")
        print(f"- Slowest: {slowest['url']} ({slowest['response_time_ms']:.0f} ms)")

    if down:
        print("\nDown sites:")
        for r in down:
            reason = r["error"] or f"status {r['status_code']}"
            print(f"- {r['url']} ({reason})")



if __name__ == "__main__":
    main()
