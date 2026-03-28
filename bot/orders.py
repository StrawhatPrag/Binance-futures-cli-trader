from bot.client import create_futures_order
from bot.validators import validate_basic_inputs, validate_exchange_rules
from bot.logger import logger

def _format_response(success: bool, response: dict = None, error_msg: str = None) -> dict:
    if not success: 
        return {"success": False, "error": error_msg}
    
    # Bug Fix: Ensure response is a dict to prevent AttributeError
    if not response:
        response = {}
        
    return {
        "success": True,
        "orderId": response.get("orderId", "N/A"),
        "status": response.get("status", "UNKNOWN"),
        "symbol": response.get("symbol", "UNKNOWN"),
        "side": response.get("side", "UNKNOWN"),
        "executedQty": response.get("executedQty", "0"),
        "avgPrice": response.get("avgPrice", "0.0")  # Weakness 1: Extract avgPrice
    }

def place_market_order(symbol: str, side: str, quantity: float, dry_run: bool = False) -> dict:
    try:
        # Centralized pre-trade validations
        validate_basic_inputs(symbol, side, 'MARKET', quantity)
        validate_exchange_rules(symbol, quantity, dry_run=dry_run)
        
        response = create_futures_order(symbol=symbol, side=side, order_type='MARKET', quantity=quantity, dry_run=dry_run)
        return _format_response(True, response=response)
        
    except ValueError as ve:
        logger.error(f"Validation Error: {ve}")
        return _format_response(False, error_msg=str(ve))
    except Exception as e:
        logger.error(f"Failed to execute MARKET order: {e}")
        return _format_response(False, error_msg=str(e))

def place_limit_order(symbol: str, side: str, quantity: float, price: float, dry_run: bool = False) -> dict:
    try:
        # Centralized pre-trade validations
        validate_basic_inputs(symbol, side, 'LIMIT', quantity, price)
        validate_exchange_rules(symbol, quantity, price, dry_run=dry_run)
        
        response = create_futures_order(symbol=symbol, side=side, order_type='LIMIT', quantity=quantity, price=price, timeInForce='GTC', dry_run=dry_run)
        return _format_response(True, response=response)
        
    except ValueError as ve:
        logger.error(f"Validation Error: {ve}")
        return _format_response(False, error_msg=str(ve))
    except Exception as e:
        logger.error(f"Failed to execute LIMIT order: {e}")
        return _format_response(False, error_msg=str(e))
