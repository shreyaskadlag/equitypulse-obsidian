import pandas as pd
import requests
import yfinance as yf


def search_stocks(query: str, max_results: int = 8) -> list[dict]:
    """Search stocks by name or partial symbol without needing .NS or .BO."""
    q = query.strip()
    if len(q) < 2:
        return []

    quotes = []
    try:
        res = yf.Search(q, max_results=max_results * 2)
        quotes = getattr(res, "quotes", []) or []
    except Exception:
        quotes = []

    if not quotes:
        try:
            url = "https://query2.finance.yahoo.com/v1/finance/search"
            headers = {"User-Agent": "Mozilla/5.0"}
            r = requests.get(
                url,
                params={"q": q, "quotesCount": max_results * 2},
                headers=headers,
                timeout=8,
            )
            quotes = r.json().get("quotes", [])
        except Exception:
            return []

    results, seen = [], set()
    for item in quotes:
        sym = item.get("symbol", "")
        qtype = (item.get("quoteType") or "").upper()
        if not sym or sym in seen or qtype not in ("EQUITY", "ETF", ""):
            continue
        seen.add(sym)
        name = item.get("shortname") or item.get("longname") or sym
        exch = item.get("exchDisp") or item.get("exchange") or ""
        priority = 0 if sym.endswith(".NS") else (1 if sym.endswith(".BO") else 2)
        results.append({"symbol": sym, "name": name, "exchange": exch, "priority": priority})

    results.sort(key=lambda x: x["priority"])
    return results[:max_results]


def fetch_daily_ohlcv(ticker: str, period: str = "2y") -> pd.DataFrame:
    df = yf.download(ticker, period=period, interval="1d", auto_adjust=True, progress=False)
    if df.empty:
        return df
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    date_col = "Datetime" if "Datetime" in df.columns else "Date"
    df.rename(columns={date_col: "Date"}, inplace=True)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.dropna(subset=["Close"])
    for col in ["Open", "High", "Low", "Close"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Close"])
    return df.sort_values("Date").reset_index(drop=True)


def fetch_news(ticker: str) -> list:
    try:
        return yf.Ticker(ticker).news or []
    except Exception:
        return []


def score_headline_sentiment(title: str) -> str:
    text = title.lower()
    pos_words = [
        "surge", "rally", "gain", "jump", "soar", "beat", "growth",
        "profit", "upgrade", "buy", "record", "rise", "up", "boost", "high",
    ]
    neg_words = [
        "drop", "fall", "plunge", "miss", "loss", "downgrade", "sell",
        "weak", "crash", "cut", "decline", "down", "slump", "risk", "low",
    ]
    pos = sum(1 for w in pos_words if w in text)
    neg = sum(1 for w in neg_words if w in text)
    if pos > neg:
        return "Bullish"
    if neg > pos:
        return "Bearish"
    return "Neutral"
