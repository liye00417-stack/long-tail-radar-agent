# Superteam Long Tail — Submission Pack

Track: **AI Agents with CoinGecko Data**
Project: **Long-Tail Token Radar Agent**
Repo: https://github.com/liye00417-stack/long-tail-radar-agent
Superteam profile: https://superteam.fun/earn/t/liyongye
Deadline: 2026-12-15 23:59 UTC (2026-12-16 07:59 Beijing)

---

## Submission copy (English, paste-ready)

**Title:** Long-Tail Token Radar Agent — CoinGecko anomaly scan × Solana on-chain verification

**One-liner:** An agent that scans the long tail of the market with CoinGecko data, flags volume/momentum anomalies, verifies Solana mints on-chain, and explains every score in a shareable Chinese brief.

**Description:**

Most retail attention chases the top 20 coins. The interesting moves — and the traps — happen in the long tail: small/mid-cap tokens where volume suddenly explodes, momentum spikes, or wash trading fakes both. Long-Tail Token Radar Agent watches that zone for you.

How it works:

1. **CoinGecko scan (core data source).** The agent pulls `/coins/markets` (volume-sorted, 24h/7d change) from the CoinGecko API and filters to the long-tail band ($50K–$300M market cap). For the top candidates it calls `/coins/{id}` to resolve contract addresses per platform.
2. **Explainable scoring.** Each candidate gets an Opportunity score (volume/market-cap anomaly, 24h and 7d momentum, market-cap elasticity zone, on-chain activity) and a Risk score (tiny market cap, suspected wash trading when volume/market-cap > 1.5, extreme volatility, low circulating ratio, unknown supply, thin liquidity). Every point carries a human-readable reason — no black box.
3. **Solana on-chain verification.** For candidates with a Solana mint, the agent runs read-only JSON-RPC checks against Solana mainnet: `getTokenSupply`, `getAccountInfo`, `getSignaturesForAddress`, `getSlot`. A mint that doesn't exist on-chain raises the risk score; recent signature activity raises the opportunity score. No wallet, no signing, no private keys.
4. **Chinese brief.** One click produces a forwardable text brief (top movers, scores, signals, warnings) for Chinese-speaking communities, who are underserved by English-only dashboards. A web UI shows the same data as score cards.

Verified live during the hackathon: a real scan over 300 CoinGecko markets found 197 long-tail candidates and ranked 20 anomalies (e.g. EDEN opportunity 83 / risk 45 with a wash-trading warning; PONS 68 / 20). Sample output in `docs/live-brief.txt`, screenshot in `docs/screenshot.png`.

Zero third-party dependencies (Python 3.10+ standard library). No API key? It still runs in a clearly-labelled mock mode; live failures degrade gracefully instead of dying mid-demo.

Heuristic demo tool — not financial advice. Market data by CoinGecko (attribution in UI, brief, and API responses).

**How CoinGecko is used:** `/coins/markets` for the scan, `/coins/{id}` for platform/mint resolution; Pro API host with `x-cg-pro-api-key` (Demo key also supported). Attribution shown in the UI footer, the brief, and the `/api/scan` response.

**How Solana is used:** read-only mainnet JSON-RPC (`getTokenSupply`, `getAccountInfo`, `getSignaturesForAddress`, `getSlot`) to verify mints and gauge on-chain activity; results feed the scoring.

**Links to fill at submission:** demo video (≤3 min, public), repo above, screenshot `docs/screenshot.png`.

---

## 3-minute demo video script

| Time | Screen | Voiceover (EN) |
|---|---|---|
| 0:00–0:25 | Title / repo README | "The top 20 coins get all the attention. The long tail is where moves — and traps — happen. This is Long-Tail Token Radar Agent, built for the CoinGecko × Superteam Long Tail hackathon." |
| 0:25–0:50 | Terminal: `python3 app.py`, open localhost | "Zero dependencies, Python standard library only. It starts in seconds. The badge says CoinGecko live data — this is real market data, not a mock." |
| 0:50–1:30 | Click 运行扫描 (Run scan), scroll score cards | "The agent scans 300 markets from CoinGecko's `/coins/markets`, filters to the $50K–$300M long-tail band — 197 candidates in this run — and ranks anomalies. EDEN: opportunity 83, but volume is 3.8× its market cap, so it also gets a wash-trading warning. Every score explains itself." |
| 1:30–2:00 | Highlight a low-risk card (PONS/SKYAI), then brief panel | "PONS scores 68 opportunity, 20 risk — worth a deeper look. One click turns the scan into a shareable Chinese brief for communities that English dashboards ignore." |
| 2:00–2:35 | Code: `agent/solana.py`, terminal RPC result | "For Solana mints, the agent verifies on-chain via read-only JSON-RPC — token supply, account existence, recent signatures, current slot. Fake mint, higher risk. No wallet, no keys, ever." |
| 2:35–3:00 | README roadmap + attribution footer | "Next: historical volume baselines, holder concentration, scheduled alerts. Market data by CoinGecko. Code is public — link in the submission. Thanks for watching." |

Recording notes: 1080p screen capture, browser zoom 110%, run one live scan before recording so cards are populated; keep the "CoinGecko 实时数据" (live data) badge visible in the first minute; do not show `.env` or any API key on screen.
