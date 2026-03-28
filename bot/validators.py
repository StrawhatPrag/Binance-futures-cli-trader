from typing import Dict, Any
from binance.client import Client
from config import get_config
from bot.logger import logger

# In-memory dictionary cache for storing Binance exchange rules
_exchange_cache: Dict[str, Dict[str, float]] = {}

def load_exchange_cache():
    """
    Fetches the `exchangeInfo` endpoint once and caches the `LOT_SIZE` and `MIN_NOTIONAL`
    rules into an in-memory dictionary. This prevents redundant API calls and rate-limiting.
    """
    if _exchange_cache:
        return
        
    logger.info("Startup phase: Fetching and caching Binance exchange rules (exchangeInfo)...")
    try:
        # Initialize an explicit public client. 
        # Sending dummy/invalid keys in the header for a public endpoint will cause Binance to return 401 Unauthorized.
        client = Client(testnet=True)
        config_data = get_config()
        client.FUTURES_URL = config_data.get("base_url")
        
        exchange_info = client.futures_exchange_info()
        
        for symbol_info in exchange_info['symbols']:
            symbol = symbol_info['symbol']
            filters = {f['filterType']: f for f in symbol_info['filters']}
            
            _exchange_cache[symbol] = {}
            
            if 'LOT_SIZE' in filters:
                _exchange_cache[symbol]['LOT_SIZE'] = float(filters['LOT_SIZE']['minQty'])
                
            if 'MIN_NOTIONAL' in filters:
                _exchange_cache[symbol]['MIN_NOTIONAL'] = float(filters['MIN_NOTIONAL']['notional'])
                
        logger.info(f"Successfully cached exchange rules for {len(_exchange_cache)} symbols.")
        
    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Failed to populate exchange cache: {e}")
        raise RuntimeError("Could not connect to Binance to load exchange filters.")

def validate_basic_inputs(symbol: str, side: str, order_type: str, quantity: float, price: float = None):
    """
    Validates structural integrity of user inputs strictly before routing.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Invalid symbol format provided.")
        
    if side not in ['BUY', 'SELL']:
        raise ValueError(f"Side must be 'BUY' or 'SELL'. You provided '{side}'.")
        
    if order_type not in ['MARKET', 'LIMIT']:
        raise ValueError(f"Order type must be 'MARKET' or 'LIMIT'. You provided '{order_type}'.")
        
    if quantity <= 0:
        raise ValueError("Quantity must be strictly greater than 0.")
        
    if order_type == 'LIMIT' and (price is None or price <= 0):
        raise ValueError("Price must be strictly greater than 0 for LIMIT orders.")

def validate_exchange_rules(symbol: str, quantity: float, price: float = None, dry_run: bool = False):
    """
    Validates the order parameters dynamically against the in-memory `_exchange_cache`.
    """
    if not _exchange_cache:
        load_exchange_cache()

    logger.info(f"Validating exchange rules for {symbol} against local memory cache...")
    
    # 1. Existence check
    if symbol not in _exchange_cache:
        raise ValueError(f"Symbol '{symbol}' is not supported on Binance Futures.")
        
    rules = _exchange_cache[symbol]
    
    # 2. LOT_SIZE validation
    if 'LOT_SIZE' in rules:
        min_qty = rules['LOT_SIZE']
        if quantity < min_qty:
            raise ValueError(f"Validation Failed: Quantity {quantity} is below the LOT_SIZE minimum of {min_qty}.")
            
    # 3. MIN_NOTIONAL validation
    if price and 'MIN_NOTIONAL' in rules:
        min_notional = rules['MIN_NOTIONAL']
        notional_value = quantity * price
        if notional_value < min_notional:
            raise ValueError(f"Validation Failed: Order notional value {notional_value} is below the SECURED MIN_NOTIONAL of {min_notional}.")
            
    logger.info(f"Exchange rule validation passed successfully for {symbol} using local cache.")

