import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.mock_data import MOCK_COINS          # noqa: E402
from agent.radar import score_coin, scan, chinese_brief  # noqa: E402


class RadarTest(unittest.TestCase):
    def test_mock_scan_ranks_and_briefs(self):
        rows = scan(MOCK_COINS, solana_client=None)
        self.assertTrue(rows)
        self.assertTrue(all(0 <= r["risk"] <= 100 for r in rows))
        self.assertIn("CoinGecko", chinese_brief(rows, "mock"))

    def test_ghost_volume_is_high_risk(self):
        ghost = next(c for c in MOCK_COINS if c["id"] == "mock-ghost")
        r = score_coin(ghost)
        self.assertGreaterEqual(r["risk"], 65)
        self.assertTrue(any("刷量" in x or "换手" in x for x in r["risks"]))

    def test_big_cap_filtered_out(self):
        big = dict(MOCK_COINS[0], market_cap=50_000_000_000)
        self.assertEqual(scan([big], solana_client=None), [])


if __name__ == "__main__":
    unittest.main()
