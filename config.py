import os
from dotenv import load_dotenv

def get_config() -> dict:
    """
    Safely loads and validates Binance API configuration from environment variables.
    Automatically loads variables from a .env file if it exists.
    """
    # Load environment variables from a .env file
    load_dotenv()
    
    api_key = os.getenv("BINANCE_API_KEY")
    secret_key = os.getenv("BINANCE_SECRET_KEY")
    
    if not api_key or not secret_key:
        raise ValueError(
            "Missing Binance API credentials. Please ensure both 'BINANCE_API_KEY' "
            "and 'BINANCE_SECRET_KEY' are defined in your environment or .env file."
        )
        
    return {
        "api_key": api_key,
        "secret_key": secret_key,
        "base_url": "https://testnet.binancefuture.com"
    }
