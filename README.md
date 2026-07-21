# Surface Scanner

Created by [@KylerChan](https://github.com/KylerChan)

Surface Scanner is a simple Python tool that checks a list of endpoints and compares how a target website responds to different client types.

It currently tests three user-agent profiles:

* Mobile
* Desktop
* Bot

The goal is to highlight endpoints where a server behaves differently depending on the client making the request.

## Features

* Scans a predefined list of endpoints
* Sends requests using Mobile, Desktop, and Bot user agents
* Compares HTTP status codes between all three client types
* Flags endpoints where responses differ
* Uses an adaptive request delay based on server responses
* Applies slight randomization to request timing
* Saves scan results to a `.txt` file inside the `results/` directory
* Displays HTTP status codes with colored terminal output

## How it works

For each endpoint, Surface Scanner sends three requests:

```text
Phone User Agent
Desktop User Agent
Bot User Agent
```

The returned HTTP status codes are then compared.

If all three responses match:

```text
Condition: no_anomaly
```

If one or more responses differ:

```text
Condition: treated_differently
```

A different response does not automatically mean that an endpoint is vulnerable. It simply indicates that the server is treating one client type differently from another and may be worth investigating further.

## Adaptive request delay

Surface Scanner adjusts the delay between requests depending on how the target server responds.

The default delay starts at:

```text
0.8 seconds
```

The delay is updated after each request:

| Response        |     Delay change |
| --------------- | ---------------: |
| `200`           |          `-0.1s` |
| `429`           |          `+1.0s` |
| `5xx`           |          `+0.5s` |
| Request failure |          `+0.5s` |
| Other responses | No direct change |

After the adjustment, a randomized multiplier between `0.9` and `1.1` is applied.

The final delay is limited to:

```text
Minimum: 0.3 seconds
Maximum: 3.0 seconds
```

This allows the scanner to slow down when a server begins returning rate limits or errors instead of continuing to send requests at the same interval.

## Requirements

* Python 3.9+
* `requests`
* `colorama`

Install the required dependencies with:

```bash
pip install requests colorama
```

## Usage

Clone the repository:

```bash
git clone https://github.com/KylerChan/surface-scanner.git
```

Enter the project directory:

```bash
cd surface-scanner
```

Run the scanner:

```bash
python main.py
```

You will first be asked for the target URL:

```text
What is the URL you want to check results from? (e.g. https://example.com)
> https://example.com
```

You will then be asked for a name for the output file:

```text
What do you want to name the output file?
> example-scan
```

The completed report will be saved as:

```text
results/example-scan.txt
```

## Example output

```text
[surface-scanner] /admin:
Condition: treated_differently
    - Phone User Agent: 200
    - Desktop User Agent: 403
    - Bot User Agent: 403

[surface-scanner] /api:
Condition: no_anomaly
    - Phone User Agent: 404
    - Desktop User Agent: 404
    - Bot User Agent: 404
```

Terminal output is color-coded by HTTP response class:

```text
2xx -> Green
3xx -> Yellow
4xx -> Red
5xx -> Magenta
```

Color formatting is not included in the saved `.txt` report.

## Configuration

Endpoints are currently defined directly inside `main.py`:

```python
list_of_endpoints = [
    "/",
    "/home",
    "/about",
    "/contact",
    "/login",
    "/admin",
    "/api",
    "/docs",
    "/health",
    "/robots.txt"
]
```

You can add or remove endpoints from this list before running the scanner.

User-agent values are also stored directly inside `main.py` and can be modified if different client profiles need to be tested.

## Project structure

```text
surface-scanner/
├── main.py
├── README.md
└── results/
```

The `results/` directory is created automatically if it does not already exist.

## Disclaimer

Surface Scanner is intended for educational purposes, authorized security testing, and testing systems you own or have explicit permission to assess.

Do not use this tool against systems without authorization.

You are responsible for how you use this software.
