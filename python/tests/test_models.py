"""Check the Python re-implementation against the numbers printed in the 2022 paper."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import population_models as pm  # noqa: E402
import sensitivity  # noqa: E402

# paper Tables 3, 4, 5 (rounded change per quarter) and Tables 6, 7
DEPENDENT = [14246, 21177, 67532, 140299]
COMPETITION = [14212, 21161, 67466, 140196]
PRED_PREY = [61251.274, 183554.496, 134897.989, 182406.983]
OVERALL = [3225321, 3524202, 3175718, 3284056]
PER_HIVE = [69569, 63676, 65716, 65862]


@pytest.mark.parametrize("i", range(4))
def test_reproduces_paper_tables(i):
    q = pm.PAPER_QUARTERS[i]
    assert pm.dependent_change(q.n_bees, q.rate, q.n_max) == pytest.approx(DEPENDENT[i], abs=1)
    assert pm.competition_change(q.n_bees, q.rate, q.n_max) == pytest.approx(COMPETITION[i], abs=1)
    assert pm.predator_prey_change(q.n_bees, q.n_tits, q.n_max) == pytest.approx(PRED_PREY[i], abs=1)
    row = pm.run()[i]
    assert row["overall"] == pytest.approx(OVERALL[i], abs=2)
    assert row["per_hive"] == pytest.approx(PER_HIVE[i], abs=1)


def test_entropy_weights_sum_to_one_and_favour_spread():
    X = np.array([[1, 10], [1, 1], [1, 30], [1, 2]], dtype=float)
    w = sensitivity.entropy_weights(X)
    assert w.sum() == pytest.approx(1)
    assert w[1] > w[0]  # constant column carries no information


def test_ranking_finds_the_driver():
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.uniform(0, 10, size=(80, 6)), columns=sensitivity.FACTORS)
    df["colonies_lost_pct"] = 2 * df["varroa_mites"] + rng.normal(0, 0.5, 80)
    table = sensitivity.rank_factors(df)
    assert table["svr"].idxmax() == "varroa_mites"
    assert table["mi"].idxmax() == "varroa_mites"


def test_sarima_picks_a_model_on_seasonal_data():
    pytest.importorskip("statsmodels")
    import sarima
    y = sarima.load(os.path.join(HERE, "data", "sample_colonies.csv"))
    order, fit = sarima.grid_search(y, max_p=1, max_q=1, max_P=1, max_Q=1)
    assert order[-1] == 4
    assert sarima.mape(y[4:], fit.fittedvalues[4:]) < 10
