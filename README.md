# Uptime Monitor (Python)

A simple CLI tool that checks website uptime + latency, retries on failures, and logs results to CSV.

## Features
- Check multiple URLs
- Measures response time (ms)
- Retrieves HTTP status codes
- Retries on failures (`--retries`)
- Logs final results to `data/logs.csv`
- Prints summary: UP count, average latency, fastest/slowest, down list

## Setup
```bash
pip install -r requirements.txt




## Sample Output

![Sample output of uptime monitor](screenshots/output.png)
