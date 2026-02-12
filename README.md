# Binance Futures Testnet - Trading Bot

A simplified Python trading bot for placing orders on **Binance Futures Testnet (USDT-M)**. Supports Market, Limit, and Stop-Market orders with a clean CLI interface, structured logging, and robust error handling.

## Features

- **Market Orders** — Instant execution at current market price
- **Limit Orders** — Execute at a specified price (GTC)
- **Stop-Market Orders** — Trigger market order when stop price is reached *(Bonus)*
- **Interactive Menu** — User-friendly interactive mode with prompts *(Bonus)*
- **Structured Logging** — Dual logging to console and file
- **Input Validation** — Validates all parameters before API calls
- **Error Handling** — Graceful handling of API errors, network failures, and invalid input

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package init
│   ├── client.py             # Binance API client wrapper (auth, signing, HTTP)
│   ├── orders.py             # Order placement logic & formatting
│   ├── validators.py         # Input validation for all order parameters
│   └── logging_config.py     # Logging setup (file + console)
├── logs/                     # Log output directory (auto-created)
│   ├── sample_market_order.log
│   └── sample_limit_order.log
├── cli.py                    # CLI entry point (argparse + interactive mode)
├── .env.example              # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Prerequisites

- Python 3.8+
- Binance Futures Testnet account

### 2. Get API Credentials

1. Go to [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **"API Key"** in the bottom left to generate credentials
4. Copy your **API Key** and **Secret Key**

### 3. Install Dependencies

```bash
# Clone the repository
git clone <repository-url>
cd trading_bot

# (Optional) Create a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
# Copy the example env file
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux

# Edit .env and paste your API credentials
```

Edit `.env`:
```env
BINANCE_API_KEY=your_actual_api_key_here
BINANCE_API_SECRET=your_actual_api_secret_here
```

## How to Run

### Command-Line Mode

#### Place a Market Order (BUY)
```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

#### Place a Limit Order (SELL)
```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 2000
```

#### Place a Stop-Market Order (SELL)
```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 90000
```

#### Check Current Price
```bash
python cli.py price --symbol BTCUSDT
```

#### View Account Info
```bash
python cli.py account
```

#### Show Help
```bash
python cli.py --help
python cli.py order --help
```

### Interactive Mode

```bash
python cli.py interactive
```

This launches a menu-driven interface where you can:
1. Place orders with guided prompts
2. Check live prices
3. View account balances

## Example Output

### Market Order
```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
=======================================================

=======================================================
  ORDER RESPONSE
=======================================================
  Order ID    : 123456789
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Quantity    : 0.01
  Executed Qty: 0.01
  Avg Price   : 97523.45
  Time        : 1739356800000
=======================================================

  ✓ Order placed successfully! Status: FILLED
```

### Limit Order
```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol      : ETHUSDT
  Side        : SELL
  Type        : LIMIT
  Quantity    : 0.5
  Price       : 2000.0
=======================================================

=======================================================
  ORDER RESPONSE
=======================================================
  Order ID    : 987654321
  Symbol      : ETHUSDT
  Side        : SELL
  Type        : LIMIT
  Status      : NEW
  Quantity    : 0.5
  Executed Qty: 0
  Price       : 2000.00
  Time        : 1739356800000
=======================================================

  ✓ Order placed successfully! Status: NEW
```

## Logging

All API interactions are logged to timestamped files in the `logs/` directory:

- **Console**: Shows INFO-level messages (user-friendly)
- **Log File**: Captures DEBUG-level details (API requests, responses, signatures)

Log files are named: `trading_bot_YYYYMMDD_HHMMSS.log`

Sample log files from actual test runs are included in the `logs/` directory.

## Error Handling

The bot handles these error scenarios gracefully:

| Error Type | Example | Handling |
|---|---|---|
| Invalid Input | Wrong symbol, negative quantity | `ValidationError` with clear message |
| API Error | Insufficient balance, invalid params | `BinanceClientError` with error code |
| Network Error | No internet, timeout | `ConnectionError` / `TimeoutError` |
| Auth Error | Wrong API key/secret | Clear message to check `.env` |

## Assumptions

1. **Testnet Only** — This bot is designed exclusively for Binance Futures Testnet. Do NOT use with real credentials.
2. **USDT-M Pairs** — Only USDT-margined futures pairs are supported (e.g., BTCUSDT, ETHUSDT).
3. **Time-in-Force** — Limit orders use GTC (Good Till Cancel) by default.
4. **No Leverage Config** — Uses the default leverage setting on the testnet account.
5. **Supported Symbols** — A curated list of popular symbols is used for validation. The list can be extended in `validators.py`.
6. **Direct REST API** — Uses direct HTTP calls with `requests` library (no `python-binance` dependency).

## Tech Stack

- **Python 3.8+**
- **requests** — HTTP client for API calls
- **python-dotenv** — Environment variable management
- **argparse** — CLI argument parsing (stdlib)
- **hmac/hashlib** — Request signing (stdlib)
- **logging** — Structured logging (stdlib)

## License

This project was created as a coding assessment submission.
