# 📈 Binance Futures Testnet Trading Bot

A clean, production-quality Python CLI application for placing **MARKET** and **LIMIT** orders on **Binance Futures Testnet (USDT-M)**.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance Testnet client factory
│   ├── orders.py            # Order placement + fill confirmation
│   ├── validators.py        # CLI input validators + precision handling
│   └── logging_config.py    # Logging setup (file + console)
├── cli.py                   # CLI entry point (argparse)
├── .env.example             # Example environment file
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## ⚙️ Setup

### 1. Clone / download the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

1. Go to **[Binance Futures Testnet](https://testnet.binancefuture.com)**.
2. Sign in with your **GitHub account**.
3. Navigate to **API Key** and generate a new key pair.
4. Copy `.env.example` → `.env` and fill in your credentials:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> ⚠️ **Never commit your `.env` file to version control.**

---

## 🚀 Usage

Run the bot from the `trading_bot/` directory.

### CLI Arguments

| Argument      | Required | Description                                   |
| ------------- | -------- | --------------------------------------------- |
| `--symbol`    | ✅       | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`)      |
| `--side`      | ✅       | `BUY` or `SELL`                               |
| `--type`      | ✅       | `MARKET` or `LIMIT`                           |
| `--quantity`  | ✅       | Order quantity (rounded to 3 decimals)        |
| `--price`     | LIMIT ✅ | Limit price (rounded to 2 decimals)           |

---

## 🧪 Test Commands — All Order Types

### 1. MARKET BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### 2. MARKET SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### 3. LIMIT BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 90000.00
```

### 4. LIMIT SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 100000.00
```

### 5. MARKET BUY — ETHUSDT

```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.1
```

### 6. LIMIT SELL — ETHUSDT

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 4000.00
```

---

## 📋 Example Output

### MARKET Order (fills immediately)

```
==================================================
  ORDER SUMMARY
==================================================
  Type     : MARKET
  Side     : BUY
  Symbol   : BTCUSDT
  Quantity : 0.01
==================================================

--------------------------------------------------
  CONFIRMED ORDER
--------------------------------------------------
  Order ID     : 13095962015
  Status       : FILLED
  Executed Qty : 0.010
  Avg Price    : 94250.50
  Total Cost   : 942.50
--------------------------------------------------

✅  Order placed successfully!
```

### LIMIT Order (stays open until price is hit)

```
==================================================
  ORDER SUMMARY
==================================================
  Type     : LIMIT
  Side     : BUY
  Symbol   : BTCUSDT
  Quantity : 0.01
  Price    : 90000.0
==================================================

--------------------------------------------------
  CONFIRMED ORDER
--------------------------------------------------
  Order ID     : 13095970001
  Status       : NEW
  Executed Qty : 0.000
  Avg Price    : 0.00
--------------------------------------------------

✅  Order placed successfully!
```

### Validation Error

```
❌  Validation Error: ❌ --price is required for LIMIT orders and must be a positive number.
```

---

## 📝 Logging

All activity is logged to **`trading.log`** in the project root with structured, timestamped entries:

```
2026-05-01 14:33:07 | INFO     | trading_bot | Initializing Binance Futures Testnet client …
2026-05-01 14:33:08 | INFO     | trading_bot | Binance Futures Testnet client ready.
2026-05-01 14:33:08 | INFO     | trading_bot | Placing MARKET BUY order | symbol=BTCUSDT | qty=0.01
2026-05-01 14:33:09 | INFO     | trading_bot | MARKET order created: { … }
2026-05-01 14:33:10 | INFO     | trading_bot | Waiting 1.0s before re-checking order status (attempt 2/3)…
2026-05-01 14:33:11 | INFO     | trading_bot | Order 13095962015 confirmed FILLED.
2026-05-01 14:33:11 | INFO     | trading_bot | Order placed successfully. orderId=13095962015
```

---

## 🔧 Precision Handling

Binance rejects orders with invalid precision. This bot auto-rounds:

| Field      | Precision  | Example                |
| ---------- | ---------- | ---------------------- |
| `quantity` | 3 decimals | `0.0155` → `0.016`    |
| `price`    | 2 decimals | `90000.567` → `90000.57` |

---

## ⚠️ Notes about Binance Testnet

- **Testnet URL**: `https://testnet.binancefuture.com`
- Testnet funds are **not real** — safe for testing.
- Testnet may have different symbol availability than production.
- Testnet API keys are **separate** from mainnet keys.
- If you receive a `"Market is closed"` error, the testnet may be under maintenance.
- MARKET orders may briefly show `NEW` before the engine fills them — this bot **polls for confirmation**.

---

## 🛡️ Security

- API keys are loaded from a `.env` file — **never hardcoded**.
- `.env` should be listed in `.gitignore` to prevent accidental commits.

---

## 📦 Dependencies

| Package          | Purpose                          |
| ---------------- | -------------------------------- |
| `python-binance` | Binance API wrapper for Python   |
| `python-dotenv`  | Load environment vars from .env  |

---

## ✅ Testing Checklist

- [ ] MARKET BUY — `BTCUSDT` → Status: FILLED
- [ ] MARKET SELL — `BTCUSDT` → Status: FILLED
- [ ] LIMIT BUY — `BTCUSDT` → Status: NEW (below market price)
- [ ] LIMIT SELL — `BTCUSDT` → Status: NEW (above market price)
- [ ] MARKET BUY — `ETHUSDT` → Status: FILLED
- [ ] LIMIT SELL — `ETHUSDT` → Status: NEW
- [ ] Log file `trading.log` contains all requests/responses
- [ ] `.env` not committed to git

---

## 📄 License

This project is provided for educational and testing purposes.
