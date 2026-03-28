import argparse
import sys
from tabulate import tabulate
from bot.orders import place_market_order, place_limit_order
from bot.validators import load_exchange_cache
from bot.logger import logger

def main():
    parser = argparse.ArgumentParser(description="Professional Binance Futures Trading Bot CLI")
    
    parser.add_argument("--symbol", type=str, required=True, help="Trading pair symbol, e.g., BTCUSDT")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL", "buy", "sell"], required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", dest="order_type", type=str, choices=["MARKET", "LIMIT", "market", "limit"], required=True, help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", type=float, required=True, help="Quantity to trade")
    parser.add_argument("--price", type=float, help="Order price (strictly required if type is LIMIT)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate an order without executing it")

    args = parser.parse_args()

    symbol = args.symbol.upper()
    side = args.side.upper()
    order_type = args.order_type.upper()
    quantity = args.quantity
    price = args.price
    dry_run = args.dry_run

    if order_type == "LIMIT" and price is None:
        print("\n❌ Error: --price is required when --type is LIMIT\n")
        logger.error("CLI Validation Block: user failed to provide '--price' modifier on a 'LIMIT' call.")
        sys.exit(1)
        
    if order_type == "MARKET" and price is not None:
        print("\n⚠️ Warning: --price is ignored for MARKET orders")
        logger.warning(f"CLI Validation Notice: '--price' modifier ({price}) provided but skipped for a 'MARKET' call.")

    # Application Startup Task: Preload the Cache Explicitly
    print(f"🔄 Initializing application... fetching live Binance exchange rules for local caching.")
    try:
        load_exchange_cache()
    except Exception as e:
        print(f"\n❌ Critical Failure During Startup: Unable to fetch live exchange rules. {e}")
        sys.exit(1)

    logger.info(f"CLI routing initiated: type={order_type}, side={side}, quantity={quantity}, symbol={symbol}, dry_run={dry_run}")

    try:
        # Route to logic (validations now occur locally without touching the API)
        if order_type == "MARKET":
            response = place_market_order(symbol, side, quantity, dry_run=dry_run)
        else:
            response = place_limit_order(symbol, side, quantity, price, dry_run=dry_run)
            
        if response.get("success"):
            order_id = response.get('orderId')
            status = response.get('status')
            
            if not order_id or order_id == "N/A" or not status:
                print("\n❌ Critical Failure: The Binance API returned an empty or malformed payload. Verify your API Keys and network connectivity.")
                logger.error("API Payload Malformed: Response contained missing keys.")
                sys.exit(1)
            
            print("\n✅ Order Execution Summary:")
            table_data = [
                ["Order ID", order_id],
                ["Symbol", response.get('symbol')],
                ["Side", response.get('side')],
                ["Status", status],
                ["Executed Quantity", response.get('executedQty')],
                ["Average Price", response.get('avgPrice')]
            ]
            print(tabulate(table_data, tablefmt="fancy_grid"))
            print("")
        else:
            print("\n❌ Order placement failed")
            print(f"Error Details: {response.get('error')}\n")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n🚨 Critical System Error: {str(e)}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
