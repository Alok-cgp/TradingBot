"""
Binance Futures Testnet API Client.
Handles authentication, request signing, and HTTP communication with the Binance API.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot")

# Binance Futures Testnet base URL
BASE_URL = "https://testnet.binancefuture.com"

# API endpoints
ENDPOINTS = {
    "order": "/fapi/v1/order",
    "account": "/fapi/v2/account",
    "ticker_price": "/fapi/v1/ticker/price",
    "exchange_info": "/fapi/v1/exchangeInfo",
    "server_time": "/fapi/v1/time",
}


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error."""

    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f"Binance API Error [{error_code}]: {message} (HTTP {status_code})")


class BinanceClient:
    """
    Low-level client for Binance Futures Testnet API.

    Handles request signing with HMAC-SHA256 and provides methods
    for authenticated and public API calls.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        """
        Initialize the Binance client.

        Args:
            api_key: Binance API key.
            api_secret: Binance API secret.
            base_url: API base URL (defaults to testnet).
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required. Check your .env file.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")

        # Configure session with default headers
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

        # Request timeout in seconds
        self.timeout = 10

        logger.info("BinanceClient initialized (testnet: %s)", self.base_url)

    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _sign(self, params: Dict[str, Any]) -> str:
        """
        Create HMAC-SHA256 signature for request parameters.

        Args:
            params: Request parameters to sign.

        Returns:
            Hex-encoded signature string.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        """
        Send an HTTP request to the Binance API.

        Args:
            method: HTTP method ('GET', 'POST', 'DELETE').
            endpoint: API endpoint path.
            params: Query/body parameters.
            signed: Whether to sign the request.

        Returns:
            Parsed JSON response.

        Raises:
            BinanceClientError: If the API returns an error.
            requests.RequestException: For network-level failures.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["recvWindow"] = 5000
            params["signature"] = self._sign(params)

        logger.debug("API Request: %s %s | Params: %s", method, url, {
            k: v for k, v in params.items() if k != "signature"
        })

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params if method == "GET" else None,
                data=params if method in ("POST", "DELETE") else None,
                timeout=self.timeout,
            )

            logger.debug("API Response: HTTP %d | Body: %s", response.status_code, response.text[:500])

            # Parse response
            data = response.json()

            # Check for API errors
            if response.status_code >= 400:
                error_code = data.get("code", -1)
                error_msg = data.get("msg", "Unknown error")
                logger.error(
                    "API Error: HTTP %d | Code: %d | Message: %s",
                    response.status_code, error_code, error_msg,
                )
                raise BinanceClientError(response.status_code, error_code, error_msg)

            return data

        except requests.exceptions.ConnectionError as e:
            logger.error("Network connection error: %s", str(e))
            raise ConnectionError(
                "Failed to connect to Binance API. Check your internet connection."
            ) from e
        except requests.exceptions.Timeout as e:
            logger.error("Request timed out: %s", str(e))
            raise TimeoutError(
                "Request to Binance API timed out. Try again later."
            ) from e
        except requests.exceptions.RequestException as e:
            logger.error("Unexpected request error: %s", str(e))
            raise

    # ── Public API Methods ─────────────────────────────────────────────

    def get_server_time(self) -> Dict[str, Any]:
        """Get Binance server time (useful for connectivity check)."""
        return self._request("GET", ENDPOINTS["server_time"])

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """
        Get current price for a symbol.

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT').

        Returns:
            Dict with 'symbol' and 'price'.
        """
        return self._request("GET", ENDPOINTS["ticker_price"], {"symbol": symbol})

    def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange trading rules and symbol information."""
        return self._request("GET", ENDPOINTS["exchange_info"])

    # ── Authenticated API Methods ──────────────────────────────────────

    def get_account(self) -> Dict[str, Any]:
        """Get futures account information (requires authentication)."""
        return self._request("GET", ENDPOINTS["account"], signed=True)

    def place_order(self, **params) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures.

        Args:
            **params: Order parameters (symbol, side, type, quantity, etc.)

        Returns:
            Order response from Binance API.
        """
        logger.info("Placing order: %s", params)
        return self._request("POST", ENDPOINTS["order"], params, signed=True)

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.

        Args:
            symbol: Trading pair symbol.
            order_id: The order ID to cancel.

        Returns:
            Cancellation response.
        """
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("DELETE", ENDPOINTS["order"], params, signed=True)

    def ping(self) -> bool:
        """
        Test connectivity to the Binance API.

        Returns:
            True if connection is successful.
        """
        try:
            self.get_server_time()
            logger.info("Binance API connectivity: OK")
            return True
        except Exception as e:
            logger.error("Binance API connectivity check failed: %s", str(e))
            return False
