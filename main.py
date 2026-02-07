import yfinance as yf
import pandas_ta as ta
import requests
import time

# =====================
# TELEGRAM SETTINGS
# =====================

BOT_TOKEN = "8252491066:AAGMhBrF4YZtoVJCLzsSFpQWqp54ZWs4wo8"
CHAT_ID = "3069833669"

def send_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

# =====================
# SIGNAL LOGIC
# =====================

def check_signals(symbol, timeframe):
    df = yf.download(symbol, period="5d", interval=timeframe)

    if len(df) < 30:
        return

    df["EMA5"] = ta.ema(df["Close"], 5)
    bb = ta.bbands(df["Close"], length=20, std=1.5)
    df["BBL"] = bb["BBL_20_1.5"]
    df["BBU"] = bb["BBU_20_1.5"]

    last = df.iloc[-2]
    current = df.iloc[-1]

    buy = (
        last["High"] < last["EMA5"] and
        last["Low"] < last["BBL"] and
        current["Low"] > last["Low"] and
        current["High"] > last["High"]
    )

    sell = (
        last["Low"] > last["EMA5"] and
        last["High"] > last["BBU"] and
        current["High"] < last["High"] and
        current["Low"] < last["Low"]
    )

    if buy:
        send_alert(f"🚨 BUY SIGNAL\n{symbol}\nTF: {timeframe}")

    if sell:
        send_alert(f"🔻 SELL SIGNAL\n{symbol}\nTF: {timeframe}")

# =====================
# SAMPLE MARKETS (we will expand later)
# =====================

symbols = [
    "^NSEI",
    "BTC-USD",
    "GC=F"
]

timeframes = ["5m", "15m", "1h"]

# =====================
# MAIN LOOP
# =====================

while True:
    for symbol in symbols:
        for tf in timeframes:
            check_signals(symbol, tf)
    time.sleep(300)
