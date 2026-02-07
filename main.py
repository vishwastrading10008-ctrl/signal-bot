import yfinance as yf
import pandas as pd
import pandas_ta as ta
import requests
import time

BOT_TOKEN = "8252491066:AAGMhBrF4YZtoVJCLzsSFpQWqp54ZWs4wo8"
CHAT_ID = "306983669"

def send_alert(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

# ================= AUTO F&O STOCK LIST =================

FO_URL = "https://archives.nseindia.com/content/fo/fo_mktlots.csv"

def load_fo():
    try:
        df = pd.read_csv(FO_URL)
        return [s + ".NS" for s in df["SYMBOL"].unique()]
    except:
        return []

STOCKS = load_fo()

# ================= MARKET GROUPS =================

MAIN = ["^NSEI","^NSEBANK","^NIFTYFIN","^NIFTYMIDCAP50"]

OTHER = [
    "^CNXMETAL","^CNXPHARMA","^CNXAUTO",
    "^CNXREALTY","^CNXFMCG","^CNXPSUBANK","^CNXOILGAS"
]

GLOBAL = [
    "BTC-USD","ETH-USD",
    "XAUUSD=X","XAGUSD=X","CL=F",
    "^DJI","^IXIC","^GSPC","^GDAXI","^N225","^FTSE",
    "EURUSD=X","EURJPY=X","USDJPY=X","GBPUSD=X"
]

# ================= SIGNAL STORE =================

TFS = ["5m","15m","1h"]

def blank():
    return {tf:{"main":[],"other":[],"stocks":[],"global":[]} for tf in TFS}

signals = blank()

# ================= STRATEGY =================

def check(symbol, tf):
    df = yf.download(symbol, period="5d", interval=tf, progress=False)

    if df is None or len(df) < 30:
        return

    df["EMA5"] = ta.ema(df["Close"], 5)
    bb = ta.bbands(df["Close"], length=20, std=1.5)

    if bb is None:
        return

    df["BBL"] = bb.iloc[:,0]
    df["BBU"] = bb.iloc[:,2]

    last = df.iloc[-2]
    curr = df.iloc[-1]

    buy = (
        last["High"] < last["EMA5"] and
        last["Low"] < last["BBL"] and
        curr["Low"] > last["Low"] and
        curr["High"] > last["High"]
    )

    sell = (
        last["Low"] > last["EMA5"] and
        last["High"] > last["BBU"] and
        curr["High"] < last["High"] and
        curr["Low"] < last["Low"]
    )

    if symbol in MAIN:
        grp="main"
    elif symbol in OTHER:
        grp="other"
    elif symbol.endswith(".NS"):
        grp="stocks"
    else:
        grp="global"

    if buy:
        signals[tf][grp].append(f"{symbol} BUY")

    if sell:
        signals[tf][grp].append(f"{symbol} SELL")

# ================= TELEGRAM DASHBOARD =================

def send_board():
    msg="📊 SIGNAL DASHBOARD\n"
    for tf in TFS:
        msg+=f"\n⏱ {tf.upper()}\n"
        msg+="MAIN: "+(" | ".join(signals[tf]["main"]) or "—")+"\n"
        msg+="OTHER: "+(" | ".join(signals[tf]["other"]) or "—")+"\n"
        msg+="STOCKS: "+(" | ".join(signals[tf]["stocks"]) or "—")+"\n"
        msg+="GLOBAL: "+(" | ".join(signals[tf]["global"]) or "—")+"\n"
    send_alert(msg)

# ================= MAIN LOOP =================

while True:
    signals = blank()

    # 5 MIN → no stocks
    fast = MAIN + OTHER + GLOBAL
    for s in fast:
        check(s, "5m")
        time.sleep(1)

    # 15m & 1h → include stocks
    slow = MAIN + OTHER + STOCKS + GLOBAL

    for s in slow:
        check(s, "15m")
        time.sleep(1)

    for s in slow:
        check(s, "1h")
        time.sleep(1)

    send_board()
    time.sleep(300)
