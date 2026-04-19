# mcp-ecpay-logistics

ECPay 物流整合 API（舊版 Form + MD5）MCP 伺服器。

[English](README.md)

## 工具

- `create_logistics_order`：建立物流訂單（`/Express/Create`；若為 CVS/C2C 範例，請包含 `SenderCellPhone` 與 `ReceiverStoreID`）
- `query_logistics_order`：查詢物流訂單（`/Helper/QueryLogisticsTradeInfo/V5`）
- `cancel_logistics_order`：取消 C2C 訂單（`/Express/CancelC2COrder`）

## 設定

複製 `.env.example` 為 `.env`，並填入：

- `ECPAY_ENV`：`stage` 或 `prod`
- `ECPAY_MERCHANT_ID`
- `ECPAY_HASH_KEY`
- `ECPAY_HASH_IV`

## 快速開始

```bash
# 環境設定
uv venv && source .venv/bin/activate
uv pip install -e .

# 測試連線
python scripts/auth/test_connection.py

# 執行 E2E 與伺服器
python tests/test_all_tools.py
python mcp_server.py
```

## CheckMacValue 規則

1. 參數排序（不含 `CheckMacValue`）
2. 前綴 `HashKey`、後綴 `HashIV`
3. URL encode 並轉小寫
4. MD5 後轉大寫
