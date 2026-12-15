# MCP 綠界物流

[![PyPI version](https://img.shields.io/pypi/v/mcp-ecpay-logistics)](https://pypi.org/project/mcp-ecpay-logistics/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-ecpay-logistics)](https://pypi.org/project/mcp-ecpay-logistics/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-ecpay-logistics)](https://github.com/asgard-ai-platform/mcp-ecpay-logistics/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-ecpay-logistics)](https://github.com/asgard-ai-platform/mcp-ecpay-logistics/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-ecpay-logistics)](https://github.com/asgard-ai-platform/mcp-ecpay-logistics/commits/main)

綠界 **物流舊制 API** 的 MCP 伺服器，透過 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) 將已簽名的建立 / 查詢 / 取消物流訂單流程暴露為 AI 可呼叫工具。

[English](README.md)

## 功能特色

- **三個 MCP 工具** — 建立、查詢、取消綠界物流訂單
- **stdio JSON-RPC 2.0** — 標準 MCP 傳輸協定
- **`@mcp.tool()` 裝飾器** — 型別化工具註冊，回傳結構化 dict
- **Legacy Form + MD5 signing** — 封裝綠界物流舊制 `CheckMacValue` 流程
- **stage / prod 切換** — 由 `ECPAY_ENV` 控制
- **支援 live smoke test** — 可打真實 API 驗證連線與工具行為

## 快速開始

### 環境需求

- Python `3.10+`
- `uv`（建議）或 `pip` 擇一
- 綠界物流憑證（`ECPAY_MERCHANT_ID`、`ECPAY_HASH_KEY`、`ECPAY_HASH_IV`）

### 安裝

`mcp-ecpay-logistics` 尚未發布到 PyPI，請由 GitHub 安裝：

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git
```

安裝後即可使用 `mcp-ecpay-logistics` 指令。也可以不安裝，直接按需執行：

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git mcp-ecpay-logistics
```

或由原始碼安裝：

```bash
git clone https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git
cd mcp-ecpay-logistics
uv sync
cp .env.example .env
uv run --env-file .env mcp-ecpay-logistics
```

請至綠界物流商店後台取得目標環境的商店代號、HashKey 與 HashIV。

### 搭配 Claude Code 使用

透過 Claude CLI 加入伺服器：

```bash
claude mcp add --transport stdio ecpay-logistics -e ECPAY_ENV=stage -e ECPAY_MERCHANT_ID=your-merchant-id -e ECPAY_HASH_KEY=your-hash-key -e ECPAY_HASH_IV=your-hash-iv -- mcp-ecpay-logistics
```

或是由原始碼 checkout 執行時，加入專案的 `.mcp.json`：

```json
{
  "mcpServers": {
    "ecpay-logistics": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "${PWD}",
      "env": {
        "PYTHONPATH": "${PWD}",
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv"
      }
    }
  }
}
```

### 搭配 Claude Desktop 使用

`~/Library/Application Support/Claude/claude_desktop_config.json`（macOS）
或 `%APPDATA%\Claude\claude_desktop_config.json`（Windows）：

```json
{
  "mcpServers": {
    "ecpay-logistics": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git", "mcp-ecpay-logistics"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv"
      }
    }
  }
}
```

### 搭配 Cursor 使用

`~/.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "ecpay-logistics": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git", "mcp-ecpay-logistics"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv"
      }
    }
  }
}
```

### 環境變數

| 變數 | 效果 |
|---|---|
| `ECPAY_ENV` | `stage` 或 `prod`，控制物流舊制 API 的 base URL。 |
| `ECPAY_MERCHANT_ID` | 每次簽名後的物流請求都會帶上的商店代號。 |
| `ECPAY_HASH_KEY` | 產生 `CheckMacValue` 時使用的 HashKey。 |
| `ECPAY_HASH_IV` | 產生 `CheckMacValue` 時使用的 HashIV。 |

MCP 伺服器是由 MCP client 啟動，而不是由你的 shell 啟動；在 `~/.zshrc` 或 `~/.bashrc` 中 export 的變數**不會**傳給伺服器。請把變數放進 client 設定的 `env` 區塊，修改後重新啟動 client。

## 工具（3）

| 工具 | 說明 |
|---|---|
| `create_logistics_order` | 以簽名後的舊制 payload 建立綠界物流訂單。需傳入 `payload` 物件，內含 `MerchantTradeNo`、`MerchantTradeDate`、`LogisticsType`、`LogisticsSubType`、`GoodsAmount`、`SenderName`、`ReceiverName`、`ServerReplyURL` 等業務欄位。 |
| `query_logistics_order` | 依 `merchant_trade_no` 或 `allpay_logistics_id` 查詢綠界物流訂單，並須帶入 `timestamp`。回傳結構化的狀態欄位，例如 `logistics_status`、`shipment_no`，以及解析後的原始 `data`。 |
| `cancel_logistics_order` | 依 `allpay_logistics_id`、`cvs_payment_no` 與 `cvs_validation_no` 取消 C2C 物流訂單。回傳 `{ok, result, allpay_logistics_id}`。 |

## 工具使用範例

> **You：** 幫我在 stage 建一筆超商物流訂單。

**AI call：** `ecpay-logistics - create_logistics_order (MCP)(payload: {"MerchantTradeNo": "LOG202605040001", "MerchantTradeDate": "2026/05/04 12:00:00", "LogisticsType": "CVS", "LogisticsSubType": "UNIMARTC2C", "GoodsAmount": 100, "GoodsName": "Demo Item", "SenderName": "Alice", "SenderCellPhone": "0912345678", "ReceiverName": "Bob", "ReceiverCellPhone": "0987654321", "ReceiverStoreID": "131386", "ServerReplyURL": "https://example.com/ecpay/callback"})`

```json
{
  "ok": true,
  "endpoint": "create_logistics_order",
  "rtn_code": "1",
  "rtn_msg": "OK",
  "allpay_logistics_id": "1234567",
  "merchant_trade_no": "LOG202605040001",
  "data": {
    "RtnCode": "1",
    "RtnMsg": "OK"
  }
}
```

**Result：** 綠界已接受這筆物流訂單，並回傳 `AllPayLogisticsID`。

> **You：** 過一段時間幫我查這筆物流訂單狀態。

**AI call：** `ecpay-logistics - query_logistics_order (MCP)(merchant_trade_no: "LOG202605040001", timestamp: 1714824000)`

```json
{
  "ok": true,
  "endpoint": "query_logistics_order",
  "logistics_status": "300",
  "allpay_logistics_id": "1234567",
  "merchant_trade_no": "LOG202605040001",
  "shipment_no": "ABC123456789",
  "data": {
    "LogisticsStatus": "300"
  }
}
```

**Result：** Tool 已回傳目前解析後的綠界物流狀態與關鍵託運識別資料。

> **You：** 幫我取消這筆 C2C 物流訂單。

**AI call：** `ecpay-logistics - cancel_logistics_order (MCP)(allpay_logistics_id: "1234567", cvs_payment_no: "CVS123", cvs_validation_no: "VAL456")`

```json
{
  "ok": true,
  "endpoint": "cancel_logistics_order",
  "result": "1|OK",
  "allpay_logistics_id": "1234567"
}
```

**Result：** 綠界已確認這筆 C2C 物流訂單的取消請求。

## 專案結構

```text
mcp-ecpay-logistics/
├── app.py                               # FastMCP 單例
├── mcp_server.py                        # 入口（stdio 傳輸）
├── config/settings.py                   # 綠界環境與 endpoint 選擇
├── connectors/ecpay_logistics_client.py # 舊制簽名、POST、response parsing
├── tools/logistics_tools.py             # create / query / cancel tools
├── scripts/auth/test_connection.py
└── tests/
    └── test_all_tools.py
```

## 開發

```bash
# Setup
uv sync
cp .env.example .env

# Connection check
uv run --env-file .env python scripts/auth/test_connection.py

# Tool E2E / smoke tests
uv run python tests/test_all_tools.py

# Run server locally
uv run --env-file .env mcp-ecpay-logistics
```

`tests/test_all_tools.py` 內含 live tool invocation 範例；`scripts/auth/test_connection.py` 則是最小可達性檢查。

## 授權

MIT License — 詳見 [LICENSE](LICENSE)。

## 綠界物流整合注意事項與聲明

本專案對接的是 **綠界物流舊制 API**。這些是 merchant-authenticated 的 form endpoint，不是公開匿名 API。

> **請注意：** 必填欄位會依 `LogisticsType` / `LogisticsSubType` 改變。像 CVS 流程需要 `ReceiverStoreID`，而數個 C2C 流程還需要 sender / receiver 手機欄位。README 裡的 payload 範例是整合示意，不是所有物流產品都通用的 schema。

本 server 採用綠界舊制 `CheckMacValue` 規則（排序參數、包 `HashKey` / `HashIV`、URL encode、MD5、轉大寫）。若請求被拒，請先檢查環境、商店金鑰與 payload 欄位是否完全正確。
