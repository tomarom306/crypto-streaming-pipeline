from src.storage.db_client import DatabaseClient

db = DatabaseClient()

print("="*60)
print("Database Statistics")
print("="*60)

# Total records
total = db.get_total_records()
print(f"\nTotal price records: {total}")

# Latest prices
print("\nLatest Prices:")
print("-"*60)
latest = db.get_latest_prices()
for price in latest:
    print(f"{price['symbol']:6} ${price['price_usd']:>12,.2f}  {price['fetched_at']}")

# Check each crypto
print("\n" + "="*60)
for crypto_id in ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']:
    history = db.get_price_history(crypto_id, hours=1)
    print(f"{crypto_id.upper()}: {len(history)} records in last hour")
    
    if history:
        latest = history[0]
        oldest = history[-1]
        price_change = ((latest['price_usd'] - oldest['price_usd']) / oldest['price_usd']) * 100
        print(f"  Price change: {price_change:+.2f}%")

db.close()