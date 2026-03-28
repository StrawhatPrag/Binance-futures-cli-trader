import time
import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type

from config import get_config
from bot.logger import logger

def get_client() -> Client:
    """
    Initializes and returns the Binance Client configured specifically for the Futures Testnet.
    """
    try:
        config_data = get_config()
        api_key = config_data.get("api_key")
        secret_key = config_data.get("secret_key")
        base_url = config_data.get("base_url")

        logger.info("Initializing the Binance Client for Futures Testnet...")
        
        client = Client(api_key, secret_key, testnet=True)
        client.FUTURES_URL = base_url
        client.FUTURES_TESTNET_URL = base_url
        
        return client
    
    except ValueError as config_err:
        logger.error(f"Configuration Error: {config_err}")
        raise
    except Exception as e:
        logger.error(f"Failed to initialize the Binance Client: {e}")
        raise

# Automatic exponential backoff: Retries up to 3 times for Network Drops or Request timeouts
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=10),
    stop=stop_after_attempt(3),
    retry=(retry_if_exception_type(requests.exceptions.RequestException) | 
           retry_if_exception_type(BinanceRequestException))
)
def create_futures_order(symbol: str, side: str, order_type: str, quantity: float, price: float = None, dry_run: bool = False, **kwargs) -> dict:
    req_id = f"REQ-{int(time.time() * 1000)}"
    
    if dry_run:
        logger.info(f"[{req_id}] [DRY-RUN] Simulating {order_type} {side} order for {quantity} {symbol}")
        # Return mock response
        return {
            "orderId": f"DRY-RUN-{req_id}",
            "status": "SIMULATED",
            "symbol": symbol,
            "side": side,
            "executedQty": 0
        }

    try:
        client = get_client()
        params = {'symbol': symbol, 'side': side, 'type': order_type, 'quantity': quantity}
        if price is not None:
            params['price'] = price
        params.update(kwargs)
        
        logger.info(f"[{req_id}] Sending futures order request: {params}")
        
        start_time = time.time()
        response = client.futures_create_order(**params)
        duration = round((time.time() - start_time) * 1000, 2)
        
        logger.info(f"[{req_id}] Success: Response received in {duration}ms: {response}")
        return response
        
    except BinanceAPIException as api_err:
        if api_err.status_code == 429:
            logger.warning(f"[{req_id}] Rate limit exceeded (429 HTTP).")
        logger.error(f"[{req_id}] Binance API Exception [{api_err.status_code}]: {api_err.message}")
        raise
    except BinanceRequestException as req_err:
        logger.error(f"[{req_id}] Binance Request Exception: {req_err}")
        raise
    except requests.exceptions.RequestException as net_err:
        logger.error(f"[{req_id}] Network Error: Unable to connect to Binance endpoints: {net_err}")
        raise
    except Exception as e:
        logger.error(f"[{req_id}] An unexpected error occurred during order creation: {e}")
        raise
