#!/usr/bin/env python3
"""Long-Tail Token Radar Agent — web demo server (stdlib only).

Run:  python3 app.py [--port 8765]
Then open http://127.0.0.1:8765
No COINGECKO_API_KEY -> mock mode (fictional data, labelled in UI).
"""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent


def load_dotenv():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


load_dotenv()
from agent.coingecko import CoinGeckoClient   # noqa: E402
from agent.solana import SolanaClient         # noqa: E402
from agent.radar import scan, chinese_brief   # noqa: E402

CG, SOL = CoinGeckoClient(), SolanaClient()


def run_scan(limit=20):
    coins = CG.markets(per_page=100)
    if CG.live and "mock" not in CG.last_source:
        # Enrich top long-tail candidates with Solana mint (quota-aware: max 8).
        cand = [c for c in coins if 50_000 <= (c.get("market_cap") or 0) <= 300_000_000]
        cand.sort(key=lambda c: c.get("total_volume") or 0, reverse=True)
        for c in cand[:8]:
            c["platforms"] = CG.platforms_for(c["id"])
    rows = scan(coins, SOL, limit=limit)
    return {
        "source": CG.last_source, "solana_source": SOL.last_source,
        "mock": "mock" in CG.last_source,
        "attribution": "Data by CoinGecko (https://www.coingecko.com) · Solana public RPC",
        "disclaimer": "Heuristic demo only — not financial advice.",
        "results": rows,
        "brief_zh": chinese_brief(rows, CG.last_source),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            return self._send(200, (ROOT / "static/index.html").read_bytes(),
                              "text/html; charset=utf-8")
        if parsed.path == "/api/health":
            return self._send(200, json.dumps(
                {"ok": True, "coingecko_live": CG.live, "rpc": SOL.rpc_url}, ensure_ascii=False))
        if parsed.path == "/api/scan":
            limit = int(parse_qs(parsed.query).get("limit", ["20"])[0])
            return self._send(200, json.dumps(run_scan(limit), ensure_ascii=False))
        if parsed.path == "/api/brief":
            return self._send(200, run_scan()["brief_zh"], "text/plain; charset=utf-8")
        return self._send(404, json.dumps({"error": "not found"}))

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} {fmt % args}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=int(os.getenv("PORT", "8765")))
    args = ap.parse_args()
    print(f"📡 Long-Tail Radar on http://127.0.0.1:{args.port} "
          f"(CoinGecko: {'live' if CG.live else 'MOCK — set COINGECKO_API_KEY for live'})")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
