"""
Order placement logic for Binance Futures Testnet.
Builds and submits orders through the BinanceClient, with formatted output.
"""

import logging
from typing import Any, Dict, Optional

from .client import BinanceClient, BinanceClientError
from .validators import validate_all, ValidationError

logger = logging.getLogger("trading_bot")


def _format_order_request(params: dict) -> str:
    """Format the order request summary for display."""
    lines = [
        "",
        "=" * 55,
        "  ORDER REQUEST SUMMARY",
        "=" * 55,
        f"  Symbol      : {params['symbol']}",
        f"  Side        : {params['side']}",
        f"  Type        : {params['order_type']}",
        f"  Quantity    : {params['quantity']}",
    ]
    if params.get("price"):
        lines.append(f"  Price       : {params['price']}")
    if params.get("stop_price"):
        lines.append(f"  Stop Price  : {params['stop_price']}")
    lines.append("=" * 55)
    return "\n".join(lines)


def _format_order_response(response: dict) -> str:
    """Format the order response for display."""
    lines = [
        "",
        "=" * 55,
        "  ORDER RESPONSE",
        "=" * 55,
        f"  Order ID    : {response.get('orderId', 'N/A')}",
        f"  Symbol      : {response.get('symbol', 'N/A')}",
        f"  Side        : {response.get('side', 'N/A')}",
        f"  Type        : {response.get('type', 'N/A')}",
        f"  Status      : {response.get('status', 'N/A')}",
        f"  Quantity    : {response.get('origQty', 'N/A')}",
        f"  Executed Qty: {response.get('executedQty', 'N/A')}",
    ]

    # Include price info if available
    if response.get("price") and float(response.get("price", 0)) > 0:
        lines.append(f"  Price       : {response['price']}")
    if response.get("avgPrice") and float(response.get("avgPrice", 0)) > 0:
        lines.append(f"  Avg Price   : {response['avgPrice']}")
    if response.get("stopPrice") and float(response.get("stopPrice", 0)) > 0:
        lines.append(f"  Stop Price  : {response['stopPrice']}")

    lines.append(f"  Time        : {response.get('updateTime', 'N/A')}")
    lines.append("=" * 55)
    return "\n".join(lines)


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Validate inputs, place an order, and return the result.

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair symbol (e.g., 'BTCUSDT').
        side: Order side ('BUY' or 'SELL').
        order_type: Order type ('MARKET', 'LIMIT', 'STOP_MARKET').
        quantity: Order quantity.
        price: Limit price (required for LIMIT orders).
        stop_price: Stop trigger price (required for STOP_MARKET orders).

    Returns:
        Order response dictionary from the Binance API.

    Raises:
        ValidationError: If inputs are invalid.
        BinanceClientError: If the API returns an error.
    """
    # Step 1: Validate all inputs
    logger.info("Validating order parameters...")
    validated = validate_all(symbol, side, order_type, quantity, price, stop_price)

    # Print order request summary
    summary = _format_order_request(validated)
    logger.info(summary)

    # Step 2: Build API parameters
    api_params = {
        "symbol": validated["symbol"],
        "side": validated["side"],
        "type": validated["order_type"],
        "quantity": str(validated["quantity"]),
    }

    # Add price for LIMIT orders
    if validated["order_type"] == "LIMIT":
        api_params["price"] = str(validated["price"])
        api_params["timeInForce"] = "GTC"  # Good Till Cancel

    # Add stop price for STOP_MARKET orders
    if validated["order_type"] == "STOP_MARKET":
        api_params["stopPrice"] = str(validated["stop_price"])

    # Step 3: Place the order
    logger.info("Sending order to Binance API...")

    try:
        response = client.place_order(**api_params)
    except BinanceClientError as e:
        error_msg = f"\n  ORDER FAILED: {e.message} (Error code: {e.error_code})"
        logger.error(error_msg)
        raise
    except (ConnectionError, TimeoutError) as e:
        error_msg = f"\n  ORDER FAILED (Network Error): {str(e)}"
        logger.error(error_msg)
        raise

    # Step 4: Display order response
    response_output = _format_order_response(response)
    logger.info(response_output)

    # Success message
    status = response.get("status", "UNKNOWN")
    success_msg = f"\n  ✓ Order placed successfully! Status: {status}\n"
    logger.info(success_msg)

    return response
