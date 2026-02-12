"""
CLI Entry Point for the Trading Bot.
Provides both argparse-based command-line interface and an interactive menu mode.
"""

import argparse
import os
import sys

from dotenv import load_dotenv

# Add parent directory to path for module imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceClientError
from bot.orders import place_order
from bot.validators import (
    ValidationError,
    VALID_SIDES,
    VALID_ORDER_TYPES,
    SUPPORTED_SYMBOLS,
)


# ── Banner ─────────────────────────────────────────────────────────────

BANNER = r"""
╔══════════════════════════════════════════════════════════╗
║        BINANCE FUTURES TESTNET - TRADING BOT             ║
║        ─────────────────────────────────────             ║
║        USDT-M Futures | Market • Limit • Stop            ║
╚══════════════════════════════════════════════════════════╝
"""


def create_client() -> BinanceClient:
    """
    Load API credentials and create a BinanceClient instance.

    Returns:
        Configured BinanceClient.
    """
    load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n  ERROR: API credentials not found!")
        print("  Please set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.")
        print("  See .env.example for reference.\n")
        sys.exit(1)

    return BinanceClient(api_key=api_key, api_secret=api_secret)


# ── Argparse CLI Mode ──────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot - Place orders via CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market buy 0.01 BTC
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit sell 0.5 ETH at $2000
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 2000

  # Stop-market sell 0.01 BTC with stop at $90000
  python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 90000

  # Check current price
  python cli.py price --symbol BTCUSDT

  # Interactive mode
  python cli.py interactive
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── order command ──
    order_parser = subparsers.add_parser("order", help="Place a new order")
    order_parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)",
    )
    order_parser.add_argument(
        "--side", "-S",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL",
    )
    order_parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    order_parser.add_argument(
        "--quantity", "-q",
        required=True,
        type=float,
        help="Order quantity (e.g., 0.01)",
    )
    order_parser.add_argument(
        "--price", "-p",
        type=float,
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    order_parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        help="Stop trigger price (required for STOP_MARKET orders)",
    )

    # ── price command ──
    price_parser = subparsers.add_parser("price", help="Get current price for a symbol")
    price_parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)",
    )

    # ── account command ──
    subparsers.add_parser("account", help="Get account information")

    # ── interactive command ──
    subparsers.add_parser("interactive", help="Launch interactive menu")

    return parser


# ── Interactive Menu Mode ──────────────────────────────────────────────

def interactive_mode(client: BinanceClient, logger):
    """Run the trading bot in interactive menu mode."""
    print(BANNER)

    while True:
        print("\n┌─────────────────────────────────┐")
        print("│         MAIN MENU               │")
        print("├─────────────────────────────────┤")
        print("│  1. Place an Order              │")
        print("│  2. Check Price                 │")
        print("│  3. Account Info                │")
        print("│  4. Exit                        │")
        print("└─────────────────────────────────┘")

        choice = input("\n  Select option [1-4]: ").strip()

        if choice == "1":
            interactive_place_order(client, logger)
        elif choice == "2":
            interactive_check_price(client, logger)
        elif choice == "3":
            interactive_account_info(client, logger)
        elif choice == "4":
            print("\n  Goodbye! Happy trading.\n")
            break
        else:
            print("  Invalid choice. Please enter 1-4.")


def interactive_place_order(client: BinanceClient, logger):
    """Interactive order placement with prompts and validation."""
    print("\n  ── Place New Order ──\n")

    # Symbol
    print(f"  Supported symbols: {', '.join(SUPPORTED_SYMBOLS[:8])}...")
    symbol = input("  Symbol (e.g., BTCUSDT): ").strip()

    # Side
    print(f"  Valid sides: {', '.join(VALID_SIDES)}")
    side = input("  Side (BUY/SELL): ").strip()

    # Order type
    print(f"  Valid types: {', '.join(VALID_ORDER_TYPES)}")
    order_type = input("  Order type (MARKET/LIMIT/STOP_MARKET): ").strip()

    # Quantity
    quantity_str = input("  Quantity: ").strip()
    try:
        quantity = float(quantity_str)
    except ValueError:
        print("  ERROR: Quantity must be a number.")
        return

    # Price (for LIMIT orders)
    price = None
    if order_type.upper() in ("LIMIT",):
        price_str = input("  Price: ").strip()
        try:
            price = float(price_str)
        except ValueError:
            print("  ERROR: Price must be a number.")
            return

    # Stop price (for STOP_MARKET orders)
    stop_price = None
    if order_type.upper() == "STOP_MARKET":
        stop_price_str = input("  Stop Price: ").strip()
        try:
            stop_price = float(stop_price_str)
        except ValueError:
            print("  ERROR: Stop price must be a number.")
            return

    # Confirmation
    print(f"\n  You are about to place a {order_type.upper()} {side.upper()} order for {quantity} {symbol.upper()}")
    confirm = input("  Confirm? (y/n): ").strip().lower()

    if confirm != "y":
        print("  Order cancelled.")
        return

    try:
        place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except (ValidationError, BinanceClientError) as e:
        print(f"\n  ERROR: {e}\n")
    except Exception as e:
        logger.exception("Unexpected error during order placement")
        print(f"\n  Unexpected error: {e}\n")


def interactive_check_price(client: BinanceClient, logger):
    """Check current price for a symbol interactively."""
    symbol = input("\n  Symbol (e.g., BTCUSDT): ").strip().upper()

    try:
        result = client.get_ticker_price(symbol)
        print(f"\n  {result['symbol']}: ${float(result['price']):,.2f}\n")
    except BinanceClientError as e:
        print(f"\n  ERROR: {e}\n")
    except Exception as e:
        logger.exception("Error fetching price")
        print(f"\n  Error: {e}\n")


def interactive_account_info(client: BinanceClient, logger):
    """Display account information interactively."""
    try:
        account = client.get_account()
        balances = [
            b for b in account.get("assets", [])
            if float(b.get("walletBalance", 0)) > 0
        ]

        print("\n  ── Account Balances ──")
        print(f"  {'Asset':<10} {'Wallet Balance':<20} {'Unrealized PnL':<20}")
        print(f"  {'─'*10} {'─'*20} {'─'*20}")

        for b in balances:
            print(
                f"  {b['asset']:<10} "
                f"{float(b['walletBalance']):>18,.4f} "
                f"{float(b.get('unrealizedProfit', 0)):>18,.4f}"
            )
        print()
    except BinanceClientError as e:
        print(f"\n  ERROR: {e}\n")
    except Exception as e:
        logger.exception("Error fetching account info")
        print(f"\n  Error: {e}\n")


# ── Main Entry Point ──────────────────────────────────────────────────

def main():
    """Main entry point for the trading bot CLI."""
    logger = setup_logging()

    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        print(BANNER)
        parser.print_help()
        sys.exit(0)

    # Create client
    client = create_client()

    # Dispatch command
    if args.command == "order":
        try:
            place_order(
                client=client,
                symbol=args.symbol,
                side=args.side,
                order_type=args.order_type,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price,
            )
        except ValidationError as e:
            logger.error("Validation error: %s", e)
            print(f"\n  VALIDATION ERROR: {e}\n")
            sys.exit(1)
        except BinanceClientError as e:
            logger.error("API error: %s", e)
            print(f"\n  API ERROR: {e}\n")
            sys.exit(1)
        except (ConnectionError, TimeoutError) as e:
            logger.error("Network error: %s", e)
            print(f"\n  NETWORK ERROR: {e}\n")
            sys.exit(1)
        except Exception as e:
            logger.exception("Unexpected error")
            print(f"\n  UNEXPECTED ERROR: {e}\n")
            sys.exit(1)

    elif args.command == "price":
        try:
            result = client.get_ticker_price(args.symbol.upper())
            print(f"\n  {result['symbol']}: ${float(result['price']):,.2f}\n")
        except Exception as e:
            logger.error("Error: %s", e)
            print(f"\n  Error: {e}\n")
            sys.exit(1)

    elif args.command == "account":
        interactive_account_info(client, logger)

    elif args.command == "interactive":
        interactive_mode(client, logger)


if __name__ == "__main__":
    main()
