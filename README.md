# mcp-ecpay-logistics

MCP server for ECPay logistics integration API (legacy Form + MD5 flow).

## Tools

- `create_logistics_order`: create logistics order through `/Express/Create` (for CVS/C2C examples, include `SenderCellPhone` and `ReceiverStoreID`).
- `query_logistics_order`: query order status through `/Helper/QueryLogisticsTradeInfo/V5`.
- `cancel_logistics_order`: cancel C2C order through `/Express/CancelC2COrder`.

All tools return deterministic dict payloads with `ok`, `endpoint`, and parsed response fields.

## Configuration

Copy `.env.example` to `.env` and set:

- `ECPAY_ENV`: `stage` or `prod`
- `ECPAY_MERCHANT_ID`
- `ECPAY_HASH_KEY`
- `ECPAY_HASH_IV`

## Run

```bash
uv venv && source .venv/bin/activate
uv pip install -e .
python scripts/auth/test_connection.py
python tests/test_all_tools.py
python mcp_server.py
```

## CheckMacValue

The server uses ECPay legacy checksum rules:

1. Sort request parameters by key (excluding `CheckMacValue`)
2. Join as query string
3. Prefix `HashKey=...&` and suffix `&HashIV=...`
4. URL encode and lowercase
5. MD5 hash then uppercase
