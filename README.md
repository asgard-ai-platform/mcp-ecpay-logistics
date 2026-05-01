# mcp-ecpay-logistics

MCP server for ECPay logistics integration API (legacy Form + MD5 flow).

## Installation

> **Note**: Not yet published to PyPI. Install from source.

### From source

```bash
git clone https://github.com/asgard-ai-platform/mcp-ecpay-logistics.git
cd mcp-ecpay-logistics
uv venv && source .venv/bin/activate
uv pip install -e .
```

### Claude Code

Add to your `.mcp.json`:

```json
{
  "mcpServers": {
    "ecpay-logistics": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-ecpay-logistics/mcp_server.py"],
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

### Claude Desktop

Add to `claude_desktop_config.json` with the same structure as above.

> Once this package is published to PyPI, the install command will simplify to `pip install mcp-ecpay-logistics` and the `command` can become `mcp-ecpay-logistics` (similar to mcp-tdcc, mcp-tw-company, etc.).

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
