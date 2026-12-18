import warnings
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import acf

warnings.filterwarnings("ignore")


def compute_log_returns(prices: pd.Series) -> pd.Series:
    clean = pd.to_numeric(prices, errors="coerce").replace(0, np.nan).dropna()
    return np.log(clean / clean.shift(1)).dropna()


def reconstruct_prices(last_price: float, log_returns: np.ndarray) -> np.ndarray:
    return last_price * np.exp(np.cumsum(np.asarray(log_returns, dtype=float)))


def compute_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = (-delta.clip(upper=0)).rolling(window).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def compute_atr(df: pd.DataFrame, window: int = 14) -> float:
    high, low, close = df["High"], df["Low"], df["Close"]
    prev_close = close.shift(1)
    tr = pd.concat(
        [high - low, (high - prev_close).abs(), (low - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    atr_series = tr.rolling(window).mean().dropna()
    return float(atr_series.iloc[-1]) if not atr_series.empty else float((high - low).mean())


def select_best_arima_order(log_ret: pd.Series) -> tuple[tuple[int, int, int], pd.DataFrame]:
    candidates = [(1, 0, 0), (0, 0, 1), (1, 0, 1), (2, 0, 0), (2, 0, 1), (1, 0, 2), (2, 0, 2)]
    best_aic, best_order, rows = np.inf, (1, 0, 1), []
    for order in candidates:
        try:
            fit = ARIMA(log_ret, order=order, trend="c").fit()
            aic, bic = float(fit.aic), float(fit.bic)
            rows.append({"Order": f"ARIMA{order}", "AIC": round(aic, 2), "BIC": round(bic, 2)})
            if aic < best_aic:
                best_aic, best_order = aic, order
        except Exception:
            continue
    lb = pd.DataFrame(rows).sort_values("AIC").reset_index(drop=True) if rows else pd.DataFrame()
    return best_order, lb


def walk_forward_backtest(
    prices: pd.Series,
    order: tuple[int, int, int],
    n_splits: int = 5,
    test_size: int = 5,
) -> dict:
    log_ret = compute_log_returns(prices).values
    price_vals = pd.to_numeric(prices, errors="coerce").dropna().values
    total_eval = n_splits * test_size
    if len(log_ret) < total_eval + 40:
        return {"rmse": np.nan, "mae": np.nan, "mape": np.nan, "naive_rmse": np.nan, "dir_acc": np.nan, "actual": np.array([]), "pred": np.array([])}

    preds, actuals, naives = [], [], []
    start_idx = len(log_ret) - total_eval
    for i in range(n_splits):
        split_at = start_idx + i * test_size
        train_r = log_ret[:split_at]
        actual_r = log_ret[split_at : split_at + test_size]
        anchor = price_vals[split_at]
        try:
            pred_r = np.asarray(ARIMA(train_r, order=order, trend="c").fit().forecast(steps=test_size), dtype=float)
        except Exception:
            pred_r = np.zeros(test_size, dtype=float)
        preds.extend(reconstruct_prices(anchor, pred_r).tolist())
        actuals.extend(reconstruct_prices(anchor, actual_r).tolist())
        naives.extend(np.full(test_size, anchor, dtype=float).tolist())

    pa, aa, na = np.asarray(preds), np.asarray(actuals), np.asarray(naives)
    rmse = float(np.sqrt(mean_squared_error(aa, pa)))
    naive_rmse = float(np.sqrt(mean_squared_error(aa, na)))
    mae = float(mean_absolute_error(aa, pa))
    denom = np.where(np.abs(aa) == 0, np.nan, np.abs(aa))
    mape = float(np.nanmean(np.abs((aa - pa) / denom)) * 100)
    ad, pd_ = np.sign(np.diff(aa)), np.sign(np.diff(pa))
    dir_acc = float(np.mean(ad == pd_) * 100) if len(ad) > 0 else np.nan
    return {"rmse": rmse, "mae": mae, "mape": mape, "naive_rmse": naive_rmse, "dir_acc": dir_acc, "actual": aa, "pred": pa}


def forecast_log_return_arima(prices: pd.Series, steps: int = 30) -> dict:
    clean_prices = pd.to_numeric(prices, errors="coerce").dropna().reset_index(drop=True)
    log_ret = compute_log_returns(clean_prices)
    if len(log_ret) < 50:
        raise ValueError("Need at least 50 trading days of valid closing prices.")

    best_order, leaderboard = select_best_arima_order(log_ret)
    full_fit = ARIMA(log_ret.values, order=best_order, trend="c").fit()
    fc = full_fit.get_forecast(steps=steps)
    mean_r = np.asarray(fc.predicted_mean, dtype=float)
    ci_r = np.asarray(fc.conf_int(), dtype=float)
    last_price = float(clean_prices.iloc[-1])

    bt = walk_forward_backtest(clean_prices, best_order, n_splits=5, test_size=5)
    residuals = np.asarray(full_fit.resid, dtype=float)
    acf_vals = acf(residuals, nlags=min(15, max(2, len(residuals) // 4)), fft=True)

    return {
        "order": best_order,
        "aic": float(full_fit.aic),
        "leaderboard": leaderboard,
        "pred_prices": reconstruct_prices(last_price, mean_r),
        "lower_prices": reconstruct_prices(last_price, ci_r[:, 0]),
        "upper_prices": reconstruct_prices(last_price, ci_r[:, 1]),
        "backtest": bt,
        "acf": acf_vals,
    }


def compute_stockgro_score(df: pd.DataFrame, fc_res: dict | None) -> dict:
    close = df["Close"].dropna()
    last_close = float(close.iloc[-1])
    sma20 = float(close.rolling(20).mean().iloc[-1]) if len(close) >= 20 else last_close
    sma50 = float(close.rolling(50).mean().iloc[-1]) if len(close) >= 50 else last_close
    rsi_series = compute_rsi(close, 14).dropna()
    rsi_val = float(rsi_series.iloc[-1]) if not rsi_series.empty else 50.0
    rets = close.pct_change().dropna()
    ann_vol = float(rets.std() * np.sqrt(252) * 100) if len(rets) > 2 else 20.0
    atr = compute_atr(df, 14)

    trend_score = 50 + (20 if last_close > sma20 else -15) + (20 if sma20 > sma50 else -15)
    trend_score = int(np.clip(trend_score, 10, 98))

    if 45 <= rsi_val <= 65:
        mom_score = 80
    elif 35 <= rsi_val < 45:
        mom_score = 68
    elif rsi_val < 35:
        mom_score = 60
    elif 65 < rsi_val <= 75:
        mom_score = 52
    else:
        mom_score = 32

    risk_score = int(np.clip(100 - ann_vol * 1.4, 20, 95))

    exp_pct, target_px = 0.0, last_close * 1.05
    if fc_res is not None:
        target_px = float(fc_res["pred_prices"][-1])
        exp_pct = ((target_px - last_close) / last_close) * 100
        fc_score = int(np.clip(55 + exp_pct * 3.2, 15, 96))
    else:
        fc_score = 55

    overall = int(round(0.30 * trend_score + 0.25 * mom_score + 0.20 * risk_score + 0.25 * fc_score))
    if overall >= 70:
        verdict, bias_color = "BULLISH SETUP", "#7D9B76"
    elif overall >= 50:
        verdict, bias_color = "NEUTRAL / WATCH", "#C8A96E"
    else:
        verdict, bias_color = "CAUTIOUS / BEARISH", "#D96B43"

    entry_low = round(last_close - 0.3 * atr, 2)
    entry_high = round(last_close + 0.2 * atr, 2)
    if target_px >= last_close:
        stop_loss = round(max(0.01, last_close - 1.5 * atr), 2)
        reward = max(0.01, target_px - last_close)
        risk = max(0.01, last_close - stop_loss)
    else:
        stop_loss = round(last_close + 1.5 * atr, 2)
        reward = max(0.01, last_close - target_px)
        risk = max(0.01, stop_loss - last_close)

    return {
        "overall": overall,
        "trend": trend_score,
        "momentum": mom_score,
        "risk": risk_score,
        "forecast": fc_score,
        "rsi": round(rsi_val, 1),
        "ann_vol": round(ann_vol, 1),
        "verdict": verdict,
        "color": bias_color,
        "entry_low": entry_low,
        "entry_high": entry_high,
        "target": round(target_px, 2),
        "stop_loss": stop_loss,
        "rr_ratio": round(reward / risk, 2),
        "exp_pct": round(exp_pct, 2),
    }


def run_sma_backtest(df: pd.DataFrame, fast: int = 20, slow: int = 50) -> dict:
    bt = df[["Date", "Close"]].copy()
    bt["ret"] = bt["Close"].pct_change().fillna(0.0)
    bt["sma_f"] = bt["Close"].rolling(fast).mean()
    bt["sma_s"] = bt["Close"].rolling(slow).mean()
    bt["signal"] = np.where(bt["sma_f"] > bt["sma_s"], 1, 0)
    bt["strat_ret"] = bt["signal"].shift(1).fillna(0) * bt["ret"]
    bt["equity_strat"] = (1 + bt["strat_ret"]).cumprod() * 100
    bt["equity_bh"] = (1 + bt["ret"]).cumprod() * 100

    strat_total = float(bt["equity_strat"].iloc[-1] - 100)
    bh_total = float(bt["equity_bh"].iloc[-1] - 100)
    active_days = bt[bt["signal"].shift(1) == 1]
    win_rate = float((active_days["ret"] > 0).mean() * 100) if len(active_days) > 0 else 0.0
    return {
        "df": bt,
        "strat_return": round(strat_total, 2),
        "bh_return": round(bh_total, 2),
        "win_rate": round(win_rate, 1),
    }
