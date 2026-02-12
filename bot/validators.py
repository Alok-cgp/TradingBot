"""
Input validation for trading bot parameters.
Validates symbols, sides, order types, quantities, and prices before API calls.
"""

from typing import Optional

# Supported trading symbols on Binance Futures Testnet
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT",
    "ADAUSDT", "SOLUSDT", "DOTUSDT", "MATICUSDT", "LTCUSDT",
    "AVAXUSDT", "LINKUSDT", "UNIUSDT", "ATOMUSDT", "ETCUSDT",
]

VALID_SIDES = ["BUY", "SELL"]
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP_MARKET"]


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize the trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., 'BTCUSDT').

    Returns:
        Normalized uppercase symbol.

    Raises:
        ValidationError: If symbol is invalid.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol is required and must be a non-empty string.")

    symbol = symbol.strip().upper()

    if not symbol.endswith("USDT"):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Only USDT-M futures pairs are supported (e.g., BTCUSDT)."
        )

    if symbol not in SUPPORTED_SYMBOLS:
        raise ValidationError(
            f"Symbol '{symbol}' is not in the supported list. "
            f"Supported symbols: {', '.join(SUPPORTED_SYMBOLS)}"
        )

    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Order side ('BUY' or 'SELL').

    Returns:
        Normalized uppercase side.

    Raises:
        ValidationError: If side is invalid.
    """
    if not side or not isinstance(side, str):
        raise ValidationError("Side is required and must be 'BUY' or 'SELL'.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )

    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Type of order ('MARKET', 'LIMIT', or 'STOP_MARKET').

    Returns:
        Normalized uppercase order type.

    Raises:
        ValidationError: If order type is invalid.
    """
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type is required.")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )

    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Order quantity.

    Returns:
        Validated quantity as float.

    Raises:
        ValidationError: If quantity is invalid.
    """
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a valid number, got: {quantity}")

    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive, got: {quantity}")

    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the order price. Required for LIMIT and STOP_MARKET orders.

    Args:
        price: Order price (can be None for MARKET orders).
        order_type: The order type to determine if price is required.

    Returns:
        Validated price as float, or None for MARKET orders.

    Raises:
        ValidationError: If price is invalid or missing when required.
    """
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError(
                f"Price is required for {order_type} orders."
            )
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price must be a valid number, got: {price}")

        if price <= 0:
            raise ValidationError(f"Price must be positive, got: {price}")

        return price

    # For MARKET orders, price is not needed
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the stop price. Required for STOP_MARKET orders.

    Args:
        stop_price: Stop trigger price.
        order_type: The order type.

    Returns:
        Validated stop price or None.

    Raises:
        ValidationError: If stop price is invalid or missing for STOP_MARKET.
    """
    if order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"Stop price must be a valid number, got: {stop_price}")

        if stop_price <= 0:
            raise ValidationError(f"Stop price must be positive, got: {stop_price}")

        return stop_price

    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Validate all order parameters at once.

    Args:
        symbol: Trading pair symbol.
        side: Order side.
        order_type: Order type.
        quantity: Order quantity.
        price: Order price (for LIMIT orders).
        stop_price: Stop price (for STOP_MARKET orders).

    Returns:
        Dictionary of validated parameters.

    Raises:
        ValidationError: If any parameter is invalid.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.strip().upper()),
        "stop_price": validate_stop_price(stop_price, order_type.strip().upper()),
    }
    return validated
