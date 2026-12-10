"""Long-tail radar scoring.

Idea: surface small/mid-cap tokens where something unusual is happening
(volume anomaly, momentum) AND grade how dangerous they look.
Score is an explainable heuristic — every point carries a Chinese reason.
Not financial advice.
"""

LONG_TAIL_MAX_MCAP = 300_000_000   # <$300M = long tail for this MVP
LONG_TAIL_MIN_MCAP = 50_000


def _clamp(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))


def score_coin(coin, solana=None):
    mcap = coin.get("market_cap") or 0
    vol = coin.get("total_volume") or 0
    ch24 = coin.get("price_change_percentage_24h") or 0
    ch7 = coin.get("price_change_percentage_7d_in_currency") or 0
    circ = coin.get("circulating_supply")
    total = coin.get("total_supply")
    vol_ratio = (vol / mcap) if mcap else 0

    signals, risks = [], []

    # --- Opportunity / anomaly score (0-100) ---
    opp = 0.0
    if vol_ratio >= 0.5:
        opp += 35; signals.append(f"成交量/市值={vol_ratio:.2f}，异常放量")
    elif vol_ratio >= 0.2:
        opp += 24; signals.append(f"成交量/市值={vol_ratio:.2f}，明显放量")
    elif vol_ratio >= 0.08:
        opp += 12; signals.append(f"成交量/市值={vol_ratio:.2f}，量能活跃")
    if ch24 >= 20:
        opp += 25; signals.append(f"24h 涨幅 {ch24:+.1f}%，动量强")
    elif ch24 >= 5:
        opp += 14; signals.append(f"24h 涨幅 {ch24:+.1f}%")
    elif ch24 <= -20:
        signals.append(f"24h 跌幅 {ch24:+.1f}%，疑似出货/崩盘")
    if 0 < mcap <= 10_000_000:
        opp += 15; signals.append("市值 <$10M，典型长尾弹性区")
    elif mcap <= 100_000_000:
        opp += 8; signals.append("市值 $10M–$100M，长尾中段")
    if ch7 >= 50:
        opp += 15; signals.append(f"7d 涨幅 {ch7:+.1f}%，趋势延续")
    elif ch7 >= 15:
        opp += 8; signals.append(f"7d 涨幅 {ch7:+.1f}%")
    if solana and solana.get("recent_signatures", 0) >= 20:
        opp += 10; signals.append(f"Solana 近期签名 {solana['recent_signatures']} 条，链上活跃")

    # --- Risk score (0-100, higher = riskier) ---
    risk = 20.0
    if mcap < 1_000_000:
        risk += 30; risks.append("市值 <$1M，极易被操纵/归零")
    elif mcap < 10_000_000:
        risk += 18; risks.append("市值 <$10M，流动性脆弱")
    if vol_ratio > 1.5:
        risk += 25; risks.append(f"成交量/市值={vol_ratio:.2f}，疑似刷量或极端投机")
    elif vol_ratio > 0.8:
        risk += 12; risks.append("换手过高，波动剧烈")
    if abs(ch24) >= 50:
        risk += 15; risks.append(f"24h 波动 {ch24:+.1f}%，追高/接刀风险大")
    if total and circ and circ / total < 0.4:
        risk += 12; risks.append(f"流通占比仅 {circ/total:.0%}，解锁抛压风险")
    if not total:
        risk += 8; risks.append("总供应量未知，增发风险不明")
    if vol < 50_000:
        risk += 12; risks.append("24h 成交量 <$50K，进出滑点大")
    if solana is not None and not solana.get("account_exists", True):
        risk += 20; risks.append("Solana 链上未找到该 mint 账户")

    opp, risk = _clamp(opp), _clamp(risk)
    grade = "🔴 高风险" if risk >= 65 else "🟡 中风险" if risk >= 40 else "🟢 相对低风险"
    verdict = ("只观察不追" if risk >= 65 and opp >= 40 else
               "值得深挖" if opp >= 40 and risk < 65 else
               "异动警报" if opp >= 40 else "平淡，跳过")
    return {
        "id": coin.get("id"), "symbol": (coin.get("symbol") or "").upper(),
        "name": coin.get("name"), "price_usd": coin.get("current_price"),
        "market_cap": mcap, "volume_24h": vol, "vol_mcap_ratio": round(vol_ratio, 3),
        "change_24h": ch24, "change_7d": ch7,
        "solana_mint": (coin.get("platforms") or {}).get("solana"),
        "opportunity": round(opp), "risk": round(risk),
        "grade": grade, "verdict": verdict, "signals": signals, "risks": risks,
        "solana": solana,
    }


def scan(coins, solana_client=None, max_mcap=LONG_TAIL_MAX_MCAP, limit=20, enrich_solana=True):
    """Filter to long tail, optionally enrich Solana mints, rank by opportunity-risk."""
    rows = []
    for coin in coins:
        mcap = coin.get("market_cap") or 0
        if not (LONG_TAIL_MIN_MCAP <= mcap <= max_mcap):
            continue
        mint = (coin.get("platforms") or {}).get("solana")
        snap = solana_client.token_snapshot(mint) if (enrich_solana and solana_client and mint) else None
        rows.append(score_coin(coin, snap))
    rows.sort(key=lambda r: (r["opportunity"] - 0.5 * r["risk"]), reverse=True)
    return rows[:limit]


def chinese_brief(rows, source_note=""):
    lines = ["📡 长尾代币雷达简报", f"数据源：{source_note or 'CoinGecko'}｜非投资建议", ""]
    if not rows:
        lines.append("本轮无长尾异动标的。")
    for i, r in enumerate(rows, 1):
        lines.append(
            f"{i}. {r['symbol']} {r['name']}｜机会 {r['opportunity']} / 风险 {r['risk']} {r['grade']}｜{r['verdict']}")
        lines.append(
            f"   市值 ${r['market_cap']:,.0f}｜24h量 ${r['volume_24h']:,.0f}｜量/市值 {r['vol_mcap_ratio']}｜24h {r['change_24h']:+.1f}%")
        for s in r["signals"][:3]:
            lines.append(f"   ▲ {s}")
        for s in r["risks"][:2]:
            lines.append(f"   ⚠ {s}")
    lines.append("")
    lines.append("Data by CoinGecko · On-chain via Solana public RPC")
    return "\n".join(lines)
