# 📡 Long-Tail Token Radar Agent（长尾代币雷达）

Superteam **Long Tail** 黑客松参赛 MVP（CoinGecko 数据 + Solana）。
扫描长尾代币的异动——市值、成交量异常、涨幅——结合 Solana 链上核验，
输出可解释的**机会分 / 风险分**和**中文简报**，带可演示 Web 界面。

> ⚠️ 启发式演示工具，非投资建议。Mock 模式数据为虚构并在界面明确标注。

![screenshot placeholder](docs/screenshot.png)
*截图说明见 [docs/SCREENSHOT.md](docs/SCREENSHOT.md)（含如何自行截取真实界面）。*

## 功能

- **CoinGecko 扫描**：`GET /coins/markets`（按成交量排序）→ 过滤长尾市值区间（$50K–$300M）
- **异动信号**：成交量/市值比、24h/7d 涨幅、市值弹性区、Solana 链上活跃度
- **风险评分**：小市值、疑似刷量（量/市值 > 1.5）、极端波动、低流通占比、供应量未知、低流动性、链上 mint 不存在
- **Solana 核验**：公开 JSON-RPC 只读调用 `getTokenSupply` / `getAccountInfo` / `getSignaturesForAddress` / `getSlot`（无钱包、无签名、无私钥）
- **中文简报**：一键生成可转发的文字简报（`/api/brief` 或 CLI）
- **Mock 模式**：无 API key 也能完整演示；实时请求失败自动降级 mock 并标注来源

## 安装与运行

要求 Python 3.10+，**零第三方依赖**（标准库实现）。

```bash
cd long-tail-radar-agent
cp .env.example .env        # 可选：填入 CoinGecko key；不填即 mock 演示
python3 app.py              # 默认 http://127.0.0.1:8765
# 或 CLI 简报：
python3 scripts/demo_cli.py
# 测试：
python3 -m unittest discover -s tests -v
```

## 配置（.env）

| 变量 | 说明 |
|---|---|
| `COINGECKO_API_KEY` | CoinGecko Demo（免费）或 Pro key；留空 = mock 模式 |
| `COINGECKO_PLAN` | `demo`（默认，`x-cg-demo-api-key`）或 `pro`（`x-cg-pro-api-key` + pro 主机） |
| `SOLANA_RPC_URL` | Solana 只读 RPC，默认 `https://api.mainnet-beta.solana.com` |
| `RADAR_MOCK` | `1` 强制 mock（离线演示） |
| `PORT` | Web 端口，默认 8765 |

**切勿提交真实密钥**：`.env` 已在 `.gitignore` 中，仓库只含 `.env.example`。

## 如何用 CoinGecko

1. 在 https://www.coingecko.com/en/api/pricing 申请免费 Demo key（黑客松免费 key 申领截止以活动页为准）。
2. 填入 `.env` 的 `COINGECKO_API_KEY`，重启 `python3 app.py`，界面徽标变为「CoinGecko 实时数据」。
3. 调用路径：`/coins/markets?vs_currency=usd&order=volume_desc&price_change_percentage=24h,7d` 扫描；
   对 Top 8 长尾候选再调 `/coins/{id}` 取 `platforms.solana` mint（markets 接口不返回合约地址，此举兼顾配额）。
4. 限流/失败时自动降级 mock 并在 API `source` 字段标注，演示不中断。

**归属标注（Attribution）**：Market data by [CoinGecko](https://www.coingecko.com)。
界面页脚、中文简报末尾、API `attribution` 字段均含此标注。

## 如何用 Solana

- 默认走 Solana 公共 mainnet RPC，只读、无需钱包；生产/高频请换自有 RPC 提供商并填 `SOLANA_RPC_URL`。
- 对每个带 Solana mint 的候选：查代币供应量与精度（`getTokenSupply`）、mint 账户是否存在
  （`getAccountInfo`）、近期签名数（`getSignaturesForAddress`，链上活跃度代理指标）、当前 slot（`getSlot`）。
- 链上结果参与评分：活跃加机会分；mint 不存在加风险分。

## API

| 路径 | 说明 |
|---|---|
| `GET /` | Web 演示界面 |
| `GET /api/scan?limit=20` | JSON：来源、是否 mock、评分结果、中文简报 |
| `GET /api/brief` | 纯文本中文简报 |
| `GET /api/health` | 健康检查（是否实时模式、RPC 地址） |

## 项目结构

```
app.py                  # Web 服务 + API（标准库 http.server）
agent/coingecko.py      # CoinGecko 客户端（live/mock 降级）
agent/solana.py         # Solana JSON-RPC 只读客户端
agent/radar.py          # 长尾过滤、机会/风险评分、中文简报
agent/mock_data.py      # 虚构演示数据（明确标注 mock）
static/index.html       # 演示界面
scripts/demo_cli.py     # CLI 简报
tests/test_radar.py     # 单元测试
docs/SCREENSHOT.md      # 截图说明
.env.example            # 配置模板（无真实密钥）
```

## 路线图（黑客松后）

- 历史量能基线（7d 均量 vs 今日量）替代静态阈值
- 持币集中度 / 流动性池深度（Solana DEX 数据）
- 定时扫描 + 异动推送（Telegram/邮件）
- 回测评分与后续涨跌的相关性，校准权重

## License

MIT（演示项目）。CoinGecko 数据使用须遵守其 API 条款与归属要求。
