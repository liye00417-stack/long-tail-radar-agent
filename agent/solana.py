"""Solana public JSON-RPC client (stdlib only).

Uses read-only methods on a public RPC endpoint (default mainnet-beta).
No wallet, no signing, no private keys — ever.
Set SOLANA_RPC_URL to use your own / provider endpoint.
Offline / failure -> mock snapshot, clearly flagged.
"""
import json
import os
import urllib.request

from .mock_data import MOCK_SOLANA

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"


class SolanaClient:
    def __init__(self, rpc_url=None, timeout=10):
        self.rpc_url = rpc_url or os.getenv("SOLANA_RPC_URL", DEFAULT_RPC)
        self.timeout = timeout
        self.last_source = "mock"

    def _rpc(self, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        req = urllib.request.Request(self.rpc_url, data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(str(data["error"])[:200])
        return data["result"]

    def token_snapshot(self, mint):
        """getTokenSupply + getAccountInfo + recent signature count for a mint."""
        if os.getenv("RADAR_MOCK", "").lower() in ("1", "true", "yes"):
            self.last_source = "mock (RADAR_MOCK=1)"
            return dict(MOCK_SOLANA, mint=mint)
        try:
            supply = self._rpc("getTokenSupply", [mint])
            info = self._rpc("getAccountInfo", [mint, {"encoding": "base64"}])
            sigs = self._rpc("getSignaturesForAddress", [mint, {"limit": 50}])
            slot = self._rpc("getSlot", [])
            self.last_source = "solana-rpc-live"
            value = supply.get("value", {})
            return {
                "mint": mint,
                "slot": slot,
                "supply_ui": value.get("uiAmount"),
                "decimals": value.get("decimals"),
                "recent_signatures": len(sigs or []),
                "account_exists": bool(info and info.get("value")),
            }
        except Exception as exc:
            self.last_source = f"mock (RPC failed: {type(exc).__name__})"
            return dict(MOCK_SOLANA, mint=mint)
