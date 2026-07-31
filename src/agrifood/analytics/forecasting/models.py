"""Candidate forecasting models for ~20-point annual series.

Each series in this project has only ~20 annual observations, so the
"tailored, accurate" claim in the project brief is delivered by trying
several classical candidates PER SERIES and letting a rolling-origin
backtest (see backtest.py) pick the winner - not by fitting one fixed model,
and deliberately not by any neural/deep-learning model, which would have no
statistical basis to generalize from so few points.

Every forecaster implements the same `fit_forecast(years, values, horizon,
interval_level) -> ForecastResult` interface so backtest.py and selector.py
can treat them interchangeably; callers are expected to catch exceptions
per-model (a numerically unstable ARIMA fit on a short series should drop
that one candidate, not crash the whole pipeline).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.exponential_smoothing.ets import ETSModel


@dataclass
class ForecastResult:
    point: np.ndarray
    lower: np.ndarray
    upper: np.ndarray


def _z_for(interval_level: float) -> float:
    alpha = 1 - interval_level
    return float(stats.norm.ppf(1 - alpha / 2))


class NaiveDriftForecaster:
    """y(T+h) = y_T + h * average historical drift; PI widens with sqrt(h)."""

    name = "naive_drift"
    min_obs = 2

    def fit_forecast(self, years: np.ndarray, values: np.ndarray, horizon: int, interval_level: float) -> ForecastResult:
        n = len(values)
        drift = (values[-1] - values[0]) / (n - 1) if n > 1 else 0.0
        if n > 1:
            fitted = values[:-1] + drift
            resid = values[1:] - fitted
            sigma = float(np.std(resid, ddof=1)) if len(resid) > 1 else float(np.std(values, ddof=0))
        else:
            sigma = 0.0
        z = _z_for(interval_level)
        steps = np.arange(1, horizon + 1)
        point = values[-1] + drift * steps
        width = z * sigma * np.sqrt(steps)
        return ForecastResult(point=point, lower=point - width, upper=point + width)


class LinearTrendForecaster:
    """OLS value ~ year, with proper prediction intervals from statsmodels."""

    name = "linear_trend"
    min_obs = 3

    def fit_forecast(self, years: np.ndarray, values: np.ndarray, horizon: int, interval_level: float) -> ForecastResult:
        X = sm.add_constant(years.astype(float))
        model = sm.OLS(values.astype(float), X).fit()
        future_years = np.arange(years[-1] + 1, years[-1] + 1 + horizon)
        Xf = sm.add_constant(future_years.astype(float), has_constant="add")
        pred = model.get_prediction(Xf)
        alpha = 1 - interval_level
        summary = pred.summary_frame(alpha=alpha)
        return ForecastResult(
            point=summary["mean"].to_numpy(),
            lower=summary["obs_ci_lower"].to_numpy(),
            upper=summary["obs_ci_upper"].to_numpy(),
        )


class ETSForecaster:
    """Damped-trend Holt-Winters (ETSModel) - damped to avoid runaway extrapolation."""

    name = "ets_damped"
    min_obs = 4

    def fit_forecast(self, years: np.ndarray, values: np.ndarray, horizon: int, interval_level: float) -> ForecastResult:
        idx = pd.period_range(start=int(years[0]), periods=len(values), freq="Y")
        series = pd.Series(values.astype(float), index=idx)
        model = ETSModel(series, error="add", trend="add", damped_trend=True, seasonal=None)
        fit = model.fit(disp=False)
        pred = fit.get_prediction(start=len(series), end=len(series) + horizon - 1)
        alpha = 1 - interval_level
        summary = pred.summary_frame(alpha=alpha)
        return ForecastResult(
            point=summary["mean"].to_numpy(),
            lower=summary["pi_lower"].to_numpy(),
            upper=summary["pi_upper"].to_numpy(),
        )


class AutoARIMAForecaster:
    """pmdarima.auto_arima, deliberately capped (max_p/q=2, max_d=1) given series length."""

    name = "auto_arima"
    min_obs = 8

    def fit_forecast(self, years: np.ndarray, values: np.ndarray, horizon: int, interval_level: float) -> ForecastResult:
        import pmdarima as pm

        model = pm.auto_arima(
            values.astype(float), seasonal=False, max_p=2, max_q=2, max_d=1,
            suppress_warnings=True, error_action="raise",
        )
        alpha = 1 - interval_level
        point, conf_int = model.predict(n_periods=horizon, return_conf_int=True, alpha=alpha)
        return ForecastResult(point=np.asarray(point), lower=conf_int[:, 0], upper=conf_int[:, 1])


ALL_CANDIDATES = [NaiveDriftForecaster(), LinearTrendForecaster(), ETSForecaster(), AutoARIMAForecaster()]
