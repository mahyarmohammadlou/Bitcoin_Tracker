# Bitcoin Price Tracker

A desktop application to track real-time Bitcoin prices.  
The project has two parts:

- **Backend (FastAPI):** Fetches BTC price from CoinGecko, with fallback to Coinbase and Binance. Includes caching to reduce API calls.  
- **Frontend (PyQt5):** Desktop app with live updating chart (PyQtGraph), current price display, and user-defined price alerts.

---

## Features
- Real-time BTC/USD price updates  
- Automatic fallback between multiple providers  
- Local caching for efficiency  
- Interactive PyQt5 UI with chart  
- Custom alert system  

---

---

## Project Structure

Bitcoin-Price-Tracker/
├── assets/                 
│   └── screenshot.png        # App screenshot for README
│
├── src/                     
│   ├── btc_main.py           # PyQt5 desktop client (UI + chart + alerts)
│   └── BTC_api.py            # FastAPI backend (price providers + cache)
│
├── ui/                      
│   └── bitcoin_tracker.ui    # Qt Designer UI file
│
├── .gitignore                # Git ignore rules
├── LICENSE.txt               # MIT License
├── README.md                 # Project documentation
└── requirements.txt          # Project dependencies


---

## Screenshot

![Bitcoin Tracker Screenshot](assets/screenshot.png)


---

## How to Run
1. Start the backend API:
   ```bash
   uvicorn BTC_api:app --reload

## License
This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.
