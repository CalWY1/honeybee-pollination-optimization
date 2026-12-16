"""Quarterly SARIMA forecast of U.S. honeybee colonies (HiMCM 2022 paper, Section 3.3.1).

Grid-searches (p, d, q)(P, D, Q, 4) up to the given bounds, keeps the lowest-AIC model, checks the
residuals (Durbin-Watson close to 2 = no first-order autocorrelation), reports in-sample MAPE and
forecasts the next quarters with a 95% interval. The paper's chosen model was
(2, 0, 3)(3, 1, 0, 4) with MAPE 1.23% and DW 1.87.

Usage:
    python sarima.py data/colonies.csv --steps 4
CSV columns: quarter (e.g. 2015Q1), colonies
Requires statsmodels.
"""
import argparse
import itertools
import warnings

import numpy as np
import pandas as pd
from statsmodels.stats.stattools import durbin_watson
from statsmodels.tsa.statespace.sarimax import SARIMAX


def load(path):
    df = pd.read_csv(path)
    idx = pd.PeriodIndex(df["quarter"], freq="Q")
    return pd.Series(df["colonies"].to_numpy(dtype=float), index=idx)


def grid_search(y, max_p=3, max_q=3, max_P=3, max_Q=1, d=0, D=1, s=4):
    best = None
    for p, q, P, Q in itertools.product(range(max_p + 1), range(max_q + 1), range(max_P + 1), range(max_Q + 1)):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = SARIMAX(y, order=(p, d, q), seasonal_order=(P, D, Q, s),
                              enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
        except Exception:
            continue
        if best is None or fit.aic < best[1].aic:
            best = ((p, d, q, P, D, Q, s), fit)
    return best


def mape(actual, fitted):
    actual, fitted = np.asarray(actual), np.asarray(fitted)
    return float(np.mean(np.abs((actual - fitted) / actual)) * 100)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--steps", type=int, default=4)
    args = ap.parse_args()

    y = load(args.csv)
    order, fit = grid_search(y)
    s = order[-1]
    print("best order (p,d,q)(P,D,Q,s):", order[:3], order[3:])
    print("AIC: %.2f" % fit.aic)
    print("Durbin-Watson: %.4f" % durbin_watson(fit.resid[s:]))
    print("in-sample MAPE: %.2f%%" % mape(y[s:], fit.fittedvalues[s:]))
    fc = fit.get_forecast(steps=args.steps)
    out = pd.concat([fc.predicted_mean.rename("forecast"), fc.conf_int(alpha=0.05)], axis=1)
    print(out.round(0).to_string())


if __name__ == "__main__":
    main()
