from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory cache
_last_price = None
_last_ts = 0
_TTL_SEC = 30  # serve cached value for up to 30s to reduce external requests

HEADERS = {"User-Agent": "BTC-Tracker/1.0 (+https://example.com)"}
TIMEOUT = httpx.Timeout(5.0, connect=5.0)

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"

async def fetch_from_coingecko(client: httpx.AsyncClient) -> float:
    r = await client.get(COINGECKO_URL)
    r.raise_for_status()
    data = r.json()
    return float(data["bitcoin"]["usd"])

async def fetch_from_coinbase(client: httpx.AsyncClient) -> float:
    r = await client.get("https://api.coinbase.com/v2/prices/BTC-USD/spot")
    r.raise_for_status()
    data = r.json()
    return float(data["data"]["amount"])

async def fetch_from_binance(client: httpx.AsyncClient) -> float:
    r = await client.get("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT")
    r.raise_for_status()
    data = r.json()
    return float(data["price"])

@app.get("/bitcoin-price")
async def get_bitcoin_price():
    global _last_price, _last_ts
    now = time.time()

    # Serve from cache if fresh
    if _last_price is not None and (now - _last_ts) < _TTL_SEC:
        return {
            "bitcoin_price_usd": _last_price,
            "source": "cache",
            "cached_seconds": int(now - _last_ts)
        }

    async with httpx.AsyncClient(headers=HEADERS, timeout=TIMEOUT) as client:
        # Try CoinGecko with lightweight retries
        for _ in range(2):
            try:
                price = await fetch_from_coingecko(client)
                _last_price, _last_ts = price, time.time()
                return {"bitcoin_price_usd": price, "source": "coingecko"}
            except Exception:
                pass

        # Fallback to Coinbase
        try:
            price = await fetch_from_coinbase(client)
            _last_price, _last_ts = price, time.time()
            return {"bitcoin_price_usd": price, "source": "coinbase"}
        except Exception:
            pass

        # Fallback to Binance
        try:
            price = await fetch_from_binance(client)
            _last_price, _last_ts = price, time.time()
            return {"bitcoin_price_usd": price, "source": "binance"}
        except Exception:
            pass

    # If all providers fail and no cache exists
    if _last_price is None:
        raise HTTPException(status_code=503, detail="Upstream price providers unavailable")

    # If all providers fail but cache exists, return stale data
    return {
        "bitcoin_price_usd": _last_price,
        "source": "stale-cache",
        "stale_seconds": int(now - _last_ts)
    }
