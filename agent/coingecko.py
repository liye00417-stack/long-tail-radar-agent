"""CoinGecko client (stdlib only).

Live mode: set COINGECKO_API_KEY (Demo key) in .env / environment.
Header per CoinGecko docs: x-cg-demo-api-key for Demo plan,
x-cg-pro-api-key + pro host for Pro plan (COINGECKO_PLAN=pro).
No key / any network failure -> deterministic mock data, clearly flagged.

Data attribution: Market data by CoinGecko (https://www.coingecko.com).
"""
import json
import os
import urllib.parse
import urllib.request

from .mock_data import MOCK_COINS

DEMO_HOST = "https://api.coingecko.com/api/v3"
PRO_HOST = "https://pro-api.coingecko.com/api/v3"


class CoinGeckoClient:
    def __init__(self, api_key=None, plan=None, timeout=12):
        self.api_key = api_key if api_key is not None else os.getenv("COINGECKO_API_KEY", "").strip()
        self.plan = (plan or os.getenv("COINGECKO_PLAN", "demo")).lower()
        self.timeout = timeout
        self.last_source = "mock"

    @property
    def live(self):
        return bool(self.api_key)

    def _get(self, path, params):
        host = PRO_HOST if self.plan == "pro" else DEMO_HOST
        url = f"{host}{path}?{urllib.parse.urlencode(params)}"
        header = "x-cg-pro-api-key" if self.plan == "pro" else "x-cg-demo-api-key"
        req = urllib.request.Request(url, headers={header: self.api_key, "accept": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def markets(self, per_page=100, page=1, vs_currency="usd"):
        """GET /coins/markets — long-tail scan source. Falls back to mock."""
        if not self.live:
            self.last_source = "mock (no COINGECKO_API_KEY)"
            return [dict(c) for c in MOCK_COINS]
        try:
            data = self._get("/coins/markets", {
                "vs_currency": vs_currency, "order": "volume_desc",
                "per_page": per_page, "page": page, "sparkline": "false",
                "price_change_percentage": "24h,7d",
            })
            # Normalise 7d field name to the mock shape.
            for c in data:
                c.setdefault("price_change_percentage_7d_in_currency",
                             c.get("price_change_percentage_7d_in_currency"))
                c.setdefault("platforms", {})
            self.last_source = "coingecko-live"
            return data
        except Exception as exc:  # rate limit / network — demo must not die
            self.last_source = f"mock (live failed: {type(exc).__name__})"
            return [dict(c) for c in MOCK_COINS]

    def platforms_for(self, coin_id):
        """GET /coins/{id} -> platforms dict (e.g. {'solana': '<mint>'}).
        /coins/markets does not return contract addresses, so live mode
        enriches only the top long-tail candidates to save quota."""
        if not self.live:
            return {}
        try:
            data = self._get(f"/coins/{coin_id}", {
                "localization": "false", "tickers": "false",
                "market_data": "false", "community_data": "false",
                "developer_data": "false"})
            return data.get("platforms") or {}
        except Exception:
            return {}

    def trending(self):
        """GET /search/trending — optional signal; mock-safe."""
        if not self.live:
            return []
        try:
            data = self._get("/search/trending", {})
            return [i["item"]["id"] for i in data.get("coins", [])]
        except Exception:
            return []
