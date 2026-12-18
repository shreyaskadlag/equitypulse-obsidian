import numpy as np
import pandas as pd
from models.arima_engine import (
    compute_log_returns,
    reconstruct_prices,
    forecast_log_return_arima,
    compute_stockgro_score,
    run_sma_backtest,
)
from models.ai_assistant import answer_tiku


def _synthetic_df(n: int = 180) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    rets = rng.normal(0.0007, 0.014, size=n)
    close = 100.0 * np.exp(np.cumsum(rets))
    return pd.DataFrame({
        "Date": pd.date_range("2026-01-01", periods=n),
        "Open": close * 0.998,
        "High": close * 1.012,
        "Low": close * 0.988,
        "Close": close,
        "Volume": rng.integers(100_000, 900_000, size=n),
    })


def test_log_return_roundtrip():
    prices = pd.Series([100.0, 103.0, 101.0, 104.0])
    lr = compute_log_returns(prices)
    rec = reconstruct_prices(prices.iloc[0], lr.values)
    assert np.allclose(rec, prices.iloc[1:].values, rtol=1e-6)


def test_forecast_and_score():
    df = _synthetic_df(180)
    fc = forecast_log_return_arima(df["Close"], steps=14)
    assert len(fc["pred_prices"]) == 14
    score = compute_stockgro_score(df, fc)
    assert 0 <= score["overall"] <= 100
    assert score["rr_ratio"] > 0


def test_sma_backtest_runs():
    df = _synthetic_df(180)
    bt = run_sma_backtest(df)
    assert "strat_return" in bt and "bh_return" in bt
    assert 0 <= bt["win_rate"] <= 100


def test_tiku_assistant_responds():
    df = _synthetic_df(180)
    score = compute_stockgro_score(df, None)
    reply = answer_tiku("how to use this app", "TEST.NS", "₹", df, None, None, score)
    assert "Step-by-Step" in reply
