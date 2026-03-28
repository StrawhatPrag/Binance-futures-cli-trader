# Binance Futures Testnet Trading Bot

## Project Overview
This project is a Python-based Command Line Interface (CLI) application designed to interact seamlessly with the Binance Futures Testnet (USDT-M). It allows users to programmatically structure and place `MARKET` and `LIMIT` orders safely in a simulated trading environment without risking real capital. The codebase highlights clean architectural principles, modular dependencies, and production-grade formatting making it highly reliable.

## Features
- **Order Placement**: Execute both `MARKET` and `LIMIT` (Good-Till-Canceled) orders.
- **CLI Interface**: Robust command-line parsing utilizing `argparse`.
- **Pre-execution Validation**: Built-in CLI parameter checks guarding against fatally invalid inputs before dispatching requests.
- **Comprehensive Error Handling**: Natively handles `BinanceAPIException`, `BinanceRequestException`, and network-related connectivity errors gracefully.
- **Robust Logging**: Detailed runtime tracking capturing parameter routing, Binance API responses, and errors natively into persistent log files.

## Project Structure
```text
trading-bot/
├── bot/
│   ├── __init__.py      # Package indicator
│   ├── client.py        # Configures and wraps the Binance futures client natively
│   ├── logger.py        # Dynamically manages runtime execution tracking
│   └── orders.py        # Contains business logic processing API transactions
├── cli.py               # The main entry point interacting with user inputs
├── config.py            # Environment variable setup and extraction
├── requirements.txt     # Locked toolchain dependencies
└── README.md            # You are reading this!
```

## Setup Instructions

### Environment Variables Setup
You must configure your Binance Testnet API keys safely as environment variables prior to running the application. The system securely scans for them at runtime. You can create a `.env` file for automated loading.

**Linux / macOS / Windows:**
Create a `.env` file in the project root:
```env
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
```

### Install Dependencies
To install the required libraries (`python-binance` and `requests`), initialize your workspace and run:

```bash
cd trading-bot
pip install -r requirements.txt
```

## Running the CLI
The application is invoked directly through `cli.py`. The tool exposes several required and optional flags:

- `--symbol`: The trading pair symbol (e.g., `BTCUSDT`).
- `--side`: The operational side (`BUY` or `SELL`).
- `--type`: Specifies the order architecture (`MARKET` or `LIMIT`).
- `--quantity`: The distinct asset quantity you wish to trade.
- `--price`: Strictly **required** if the `--type` is `LIMIT`.
- `--dry-run`: Simulates an order without executing it

You can trigger the native parser help layout at any time using:
```bash
python cli.py --help
```

## Example Commands

**Placing a standard MARKET order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Placing a standard LIMIT order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

**Running a DRY RUN order simulation:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000 --dry-run
```

## Logging
All runtime milestones and exceptions are seamlessly routed into `bot/logger.py`. The module systematically manages both successful event chains and critical tracebacks, appending them incrementally into the `logs/` directory.

A `logs/trading_bot.log` structure is natively spun up on the first execution if it doesn't already exist.

## Error Handling
The core architecture natively wraps operations to prevent Python from crashing abruptly on common transaction failures. Underlying Binance errors and general Connection Timeouts are securely intercepted by `client.py`, logged internally as explicit `<ERROR>` streams, and formatted into clean dict structures outputted directly to the CLI user before the script completes a graceful exit (`sys.exit(1)`).

## Architecture Explanation
The bot is constructed using a robust functional pipeline:
1. `cli.py` enforces user input validation securely and handles UX output representation using `tabulate`.
2. `bot/orders.py` bridges the custom logic constraints mapping to Binance specs (e.g. enforcing Good-Till-Canceled).
3. `bot/client.py` wraps the execution with `tenacity` enabling automated retries and resilient rate-limiting backpressure against transient drops.

## Example Log Output
```text
2026-03-28 - INFO - trading_bot - [REQ-1711651493000] Sending payload: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-03-28 - INFO - trading_bot - [REQ-1711651493000] Success: Response received in 204.5ms
2026-03-28 - WARNING - trading_bot - [REQ-1711651493050] RATE LIMIT EXCEEDED (429 HTTP).
2026-03-28 - ERROR - trading_bot - [REQ-1711651494000] Binance API Exception [4001]: Invalid Symbol
```

## Troubleshooting
- **ModuleNotFoundError**: Did you run `pip install -r requirements.txt` natively in your active virtual environment?
- **Authentication Error / Missing Keys**: Make sure your `.env` file is named exactly `.env` (no wrapper text) and resides in the exact same directory as your `cli.py`.
- **Invalid Symbol / Min Notional**: Double check that your `--quantity` is large enough to meet the Binance Testnet minimum contract values for USDT-M.
