"""Rank colony stressors three ways, as in the HiMCM 2022 paper (Section 3.4).

- Entropy weight method (EWM): more spread in a factor -> more information -> higher weight
- Mutual information (MI): how much knowing the factor reduces uncertainty about colony loss
- Linear support vector regression (SVR): size of each factor's weight in the fitted hyperplane

The three methods are run per state so they can confirm (or contradict) each other.

Usage:
    python sensitivity.py data/sample_stressors.csv
CSV columns: state, quarter, <one column per factor>, colonies_lost_pct
"""
import sys

import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_regression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

FACTORS = ["varroa_mites", "other_pests_parasites", "diseases", "pesticides", "other", "unknown"]
TARGET = "colonies_lost_pct"


def entropy_weights(X):
    """EWM weights for each column of X (rows = samples). Columns must be non-negative."""
    X = np.asarray(X, dtype=float)
    n = X.shape[0]
    totals = X.sum(axis=0)
    p = np.divide(X, totals, out=np.zeros_like(X), where=totals > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        plogp = np.where(p > 0, p * np.log(p), 0.0)
    e = -plogp.sum(axis=0) / np.log(n)
    d = 1 - e
    return d / d.sum()


def mi_scores(X, y, seed=0):
    return mutual_info_regression(X, y, random_state=seed)


def svr_weights(X, y):
    """|w| of a linear SVR on standardized factors, so the weights are comparable."""
    Xs = StandardScaler().fit_transform(X)
    model = SVR(kernel="linear", C=1.0, epsilon=0.1).fit(Xs, y)
    return np.abs(model.coef_.ravel())


def rank_factors(df, factors=FACTORS, target=TARGET):
    X, y = df[factors].to_numpy(), df[target].to_numpy()
    table = pd.DataFrame({
        "svr": svr_weights(X, y),
        "mi": mi_scores(X, y),
        "ewm": entropy_weights(X),
    }, index=factors)
    # average rank across the three methods (1 = most important)
    table["mean_rank"] = table.rank(ascending=False).mean(axis=1)
    return table.sort_values("mean_rank")


def main(path):
    df = pd.read_csv(path)
    for state, group in df.groupby("state"):
        print("\n== %s (%d quarters) ==" % (state, len(group)))
        print(rank_factors(group).round(4).to_string())
    print("\n== all states ==")
    print(rank_factors(df).round(4).to_string())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/sample_stressors.csv")
