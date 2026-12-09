"""Decompose, test and split an economic time series (ECON 5200 Lab 20).

A seasonal pattern that grows with the level of a series is decomposed on the log scale. ADF and
KPSS are run with the same regression and read together. A series with structural breaks is tested
regime by regime, because one test over the whole series averages across the breaks.
"""
import numpy as np
import pandas as pd
import ruptures as rpt
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import adfuller, kpss


def run_stl(series: pd.Series, period: int = 12, log_transform: bool = True, robust: bool = True):
    """STL of the series, on the log scale unless log_transform is False."""
    if log_transform:
        if (series <= 0).any():
            raise ValueError("log_transform=True needs a series that is positive everywhere")
        series = np.log(series)
    return STL(series, period=period, robust=robust).fit()


def two_by_two(adf_p: float, kpss_p: float, alpha: float = 0.05) -> str:
    """The 2x2 table's decision for an ADF and a KPSS p-value at level alpha."""
    if adf_p < alpha and kpss_p >= alpha:
        return "stationary"
    if adf_p >= alpha and kpss_p < alpha:
        return "non-stationary"
    if adf_p < alpha and kpss_p < alpha:
        return "contradictory"
    return "inconclusive"


def test_stationarity(series: pd.Series, regression: str = "c", alpha: float = 0.05) -> dict:
    """ADF and KPSS on one series with the same regression, and the 2x2 table's decision."""
    adf = adfuller(series, regression=regression)
    kpss_result = kpss(series, regression=regression, nlags="auto")
    return {"adf_stat": adf[0], "adf_p": adf[1], "kpss_stat": kpss_result[0],
            "kpss_p": kpss_result[1], "decision": two_by_two(adf[1], kpss_result[1], alpha)}


def detect_breaks(series: pd.Series, pen: float = 2, model: str = "rbf") -> list:
    """PELT's end position for each regime; the last is len(series)."""
    return rpt.Pelt(model=model).fit(series.values).predict(pen=pen)


def regime_report(series: pd.Series, pen: float = 2, model: str = "rbf", min_obs: int = 20) -> pd.DataFrame:
    """The regimes PELT finds in the series, each tested by regime_tests."""
    return regime_tests(series, detect_breaks(series, pen, model), min_obs)


# Paste your regime_tests function (the required exercise after Part 5) below this line, unchanged.
def regime_tests(series, ends, min_obs=20):
    rows = []
    start = 0

    for end in ends:
        regime = series.iloc[start:end]

        if len(regime) >= min_obs:
            result = test_stationarity(regime)

            rows.append({
                "start": regime.index[0],
                "end": regime.index[-1],
                "n": len(regime),
                "mean": regime.mean(),
                "std": regime.std(),
                "adf_p": result["adf_p"],
                "kpss_p": result["kpss_p"],
                "decision": result["decision"]
            })

        start = end

    return pd.DataFrame(rows)
