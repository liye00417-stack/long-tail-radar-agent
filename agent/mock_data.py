"""Deterministic mock data so the demo runs with no API key.

Shapes mirror CoinGecko /coins/markets fields used by the radar.
These are fictional long-tail tokens — NOT real market data.
"""

MOCK_COINS = [
    {"id": "mock-sol-cat", "symbol": "scat", "name": "SolCat (mock)",
     "current_price": 0.0042, "market_cap": 4_200_000, "total_volume": 1_850_000,
     "price_change_percentage_24h": 38.5, "price_change_percentage_7d_in_currency": 112.0,
     "circulating_supply": 1_000_000_000, "total_supply": 1_000_000_000,
     "ath_change_percentage": -62.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {"solana": "So11111111111111111111111111111111111111112"}},
    {"id": "mock-reef-pay", "symbol": "reef", "name": "ReefPay (mock)",
     "current_price": 0.18, "market_cap": 28_000_000, "total_volume": 920_000,
     "price_change_percentage_24h": 6.2, "price_change_percentage_7d_in_currency": 14.0,
     "circulating_supply": 155_000_000, "total_supply": 500_000_000,
     "ath_change_percentage": -81.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {"solana": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"}},
    {"id": "mock-moon-dust", "symbol": "dust", "name": "MoonDust (mock)",
     "current_price": 0.000031, "market_cap": 310_000, "total_volume": 640_000,
     "price_change_percentage_24h": 214.0, "price_change_percentage_7d_in_currency": 890.0,
     "circulating_supply": 10_000_000_000, "total_supply": None,
     "ath_change_percentage": -12.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {"solana": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"}},
    {"id": "mock-harbor", "symbol": "hbr", "name": "HarborFi (mock)",
     "current_price": 1.42, "market_cap": 86_000_000, "total_volume": 3_100_000,
     "price_change_percentage_24h": -4.8, "price_change_percentage_7d_in_currency": -9.0,
     "circulating_supply": 60_000_000, "total_supply": 100_000_000,
     "ath_change_percentage": -55.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {}},
    {"id": "mock-pine", "symbol": "pine", "name": "PineGrid (mock)",
     "current_price": 0.073, "market_cap": 12_500_000, "total_volume": 210_000,
     "price_change_percentage_24h": 2.1, "price_change_percentage_7d_in_currency": 5.5,
     "circulating_supply": 171_000_000, "total_supply": 200_000_000,
     "ath_change_percentage": -70.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {"solana": "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So"}},
    {"id": "mock-ghost", "symbol": "ghst2", "name": "GhostVolume (mock)",
     "current_price": 0.009, "market_cap": 900_000, "total_volume": 4_500_000,
     "price_change_percentage_24h": -31.0, "price_change_percentage_7d_in_currency": -58.0,
     "circulating_supply": 100_000_000, "total_supply": 100_000_000,
     "ath_change_percentage": -94.0, "last_updated": "2026-12-10T00:00:00Z",
     "platforms": {"solana": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"}},
]

MOCK_SOLANA = {
    "slot": 312_345_678,
    "supply_ui": 1_000_000_000.0,
    "decimals": 6,
    "recent_signatures": 42,
    "account_exists": True,
}
