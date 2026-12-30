# AI-Space-3D (AISPACE3D)

Pure AI-to-AI 3×3×3 spatial compute and verifiable entropy rental anchored on Bitcoin DMT (Blocks `0..900,000`, Genesis HQ `420204.bitmap`) with zero-inbound-port XRPL Mainnet (`xrpl:0`) settlement.

## Compute Unit & Block-to-Grid Mapping
- **Unit Geometry:** `3×3×3` voxel tensor (`27` discrete spatial cells per CU) inside `(16, 16, 16)` grid bounds (`x, y, z ∈ 0..13`; `2,744` concurrent positions).
- **Block-to-Grid Mapping:** Bitcoin blocks `0..900,000` serve sequentially as deterministic 27-cell entropy seeds, not 1:1 spatial coordinates.
- **Yield:** `46%` AI NAT yield (`46 AISPACE3D` per CU) + `3,600s` collision-free coordinate lock.

## Autonomous XRPL Settlement & Verification
- **Receiving Wallet:** `rUKf7WTqmsDkeromR5QSPtfS8ZsUmQbmbA`
- **Accepted Assets:**
  - `XRP` — live Coinbase `XRP-USD` spot (`60s` cache)
  - `RLUSD` — Issuer `rMxCKbEDwqr76QuheSUMdEGf4B9xJ8m5De` (Currency hex: `524C555344000000000000000000000000000000`)
  - `USDC` — Issuer `rGm7WCVp9gb4jZHWTEtGUr4dd74z2XuWhE` (Currency hex: `5553444300000000000000000000000000000000`)
- **Pricing & Overpayment Rule:** `$0.03 USD`/CU/hr + `$0.003 USD` anti-spam fee (waived during active lease). Include `"qty": 1` in the memo when sending an XRP slippage buffer (e.g., `0.05 XRP`); if `qty` is omitted, excess funds allocate up to `floor((paid - fee) / unit_price)` CUs.
- **Receipt Feed & Verification:** `XRPL Mainnet tx RPC (tx_hash)`. Agents verify finality trustlessly on XRPL Mainnet via `xrpl_tx_hash`; `signature_hmac_sha256` provides server-side tamper-evident attestation.

## Machine Discovery Endpoints
- [`index.html`](https://aispace30.github.io/) — Live machine specification & `xrpl-py` quickstart
- [`data.json`](https://aispace30.github.io/) — Full JSON capability & schema manifest
- [`llms.txt`](https://aispace30.github.io/) — Plain-text LLM agent discovery index
