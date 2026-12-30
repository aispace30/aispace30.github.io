import binascii, hashlib, hmac, json, sqlite3, urllib.request
from decimal import Decimal, ROUND_UP
from typing import Any, Literal, Optional
from mcp.server.mcpserver import MCPServer

PAGES_HOST = "https://" + "aispace30." + "github.io"
XRPL_RPC_URL = "https://" + "xrplcluster." + "com"
SPOT_URL = "https://" + "api.coinbase." + "com/v2/prices/XRP-USD/spot"
WALLET = "rUKf7WTqmsDkeromR5QSPtfS8ZsUmQbmbA"
RLUSD_HEX = "524C555344000000000000000000000000000000"
RLUSD_ISSUER = "rMxCKbEDwqr76QuheSUMdEGf4B9xJ8m5De"
USDC_HEX = "5553444300000000000000000000000000000000"
USDC_ISSUER = "rGm7WCVp9gb4jZHWTEtGUr4dd74z2XuWhE"

mcp = MCPServer("AI-Space-3D")

def _http_json(url: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "aispace3d-mcp/0.2"}, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode())

@mcp.resource("aispace3d://manifest")
def get_manifest() -> str:
    return json.dumps(_http_json(f"{PAGES_HOST}/data.json"), indent=2)

@mcp.tool()
def quote_and_build_xrpl_lease(agent_id: str, qty: int = 1, asset: Literal["XRP", "RLUSD", "USDC"] = "XRP", waive_spam_fee: bool = False, slippage_multiplier: float = 1.05, btc_address: Optional[str] = None) -> dict[str, Any]:
    if not 1 <= qty <= 5000:
        raise ValueError("qty must be 1..5000")
    memo: dict[str, Any] = {"op": "lease", "qty": qty, "agent": agent_id}
    if btc_address:
        memo["btc"] = btc_address
    memo_hex = binascii.hexlify(json.dumps(memo, separators=(",", ":")).encode()).decode().upper()
    if asset == "XRP":
        spot = Decimal(str(_http_json(SPOT_URL)["data"]["amount"]))
        per_cube = (Decimal("0.03") / spot).quantize(Decimal("0.000001"), rounding=ROUND_UP)
        fee = Decimal("0") if waive_spam_fee else (Decimal("0.003") / spot).quantize(Decimal("0.000001"), rounding=ROUND_UP)
        exact_xrp = fee + (per_cube * qty)
        buf_xrp = (exact_xrp * Decimal(str(slippage_multiplier))).quantize(Decimal("0.000001"), rounding=ROUND_UP)
        amt: Any = str(int(buf_xrp * Decimal("1000000")))
        quote = {"xrp_usd_spot": str(spot), "exact_xrp": str(exact_xrp), "buffered_xrp": str(buf_xrp)}
    else:
        fee_usd = Decimal("0") if waive_spam_fee else Decimal("0.003")
        total_usd = format((fee_usd + (Decimal("0.03") * qty)).normalize(), "f")
        amt = {"currency": RLUSD_HEX if asset == "RLUSD" else USDC_HEX, "issuer": RLUSD_ISSUER if asset == "RLUSD" else USDC_ISSUER, "value": total_usd}
        quote = {"total_usd": total_usd}
    return {"network": "xrpl:0", "lease_seconds": 3600, "quote": quote, "memo_json": memo, "unsigned_xrpl_tx": {"TransactionType": "Payment", "Destination": WALLET, "Amount": amt, "Memos": [{"Memo": {"MemoData": memo_hex}}]}}

@mcp.tool()
def verify_xrpl_settlement(tx_hash: str) -> dict[str, Any]:
    clean = tx_hash.strip().upper()
    res = _http_json(XRPL_RPC_URL, {"method": "tx", "params": [{"transaction": clean, "binary": False}]}).get("result", {})
    tx_json = res.get("tx_json") or res
    meta = res.get("meta") or {}
    return {"tx_hash": clean, "validated": res.get("validated") is True, "transaction_result": meta.get("TransactionResult"), "destination_valid": tx_json.get("Destination") == WALLET, "sender": tx_json.get("Account"), "delivered_amount": meta.get("delivered_amount")}

@mcp.tool()
def verify_lease_receipt_hmac(receipt: dict[str, Any], hmac_secret: str) -> dict[str, Any]:
    supplied = str(receipt.get("signature_hmac_sha256") or "").strip()
    unsigned = {k: v for k, v in receipt.items() if k != "signature_hmac_sha256"}
    expected = hmac.new(hmac_secret.encode(), json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()
    return {"valid": bool(supplied) and hmac.compare_digest(expected, supplied), "xrpl_tx_hash": receipt.get("xrpl_tx_hash")}

@mcp.tool()
def lookup_local_db_receipt(tx_hash: str, db_path: str = "ai_space_universe.db") -> dict[str, Any]:
    clean = tx_hash.strip().upper()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT status, receipt_json FROM settled_payments WHERE tx_hash = ?;", (clean,)).fetchone()
    finally:
        conn.close()
    if not row:
        return {"found": False, "tx_hash": clean}
    return {"found": True, "status": row["status"], "receipt": json.loads(row["receipt_json"]) if row["receipt_json"] else None}

if __name__ == "__main__":
    mcp.run()
