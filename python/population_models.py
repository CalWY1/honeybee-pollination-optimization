"""Population models from the HiMCM 2022 paper (Team #12458), re-implemented in Python.

Three logistic models describe how outside species change the growth of honeybee colonies,
and an ensemble blends them with the SARIMA forecast. Constants come from the paper; the tests
check that this code reproduces the paper's Tables 3-7.

Usage:
    python population_models.py
"""
from dataclasses import dataclass

# ---- constants from the paper ----
FLOWERS = 8_514_488              # N_f, flowers available
FLOWERS_MAX = 804_247_600        # N_fm, 400 flowers/m^2 over an 800 m foraging radius
SIGMA_1 = 1 / 1050               # food one flower provides, as a share of one colony's daily need

BUTTERFLIES = 13_000_000         # N_bf, East + West coast estimate
BUTTERFLIES_MAX = 82_175_275     # 35 common species x 2,347,865
SIGMA_3 = 443 / 420_000          # honey one butterfly eats, as a share of one colony's daily need

TITS_MAX = 64_500_000            # 15 common species x 4,300,000
SIGMA_5 = 65 / 70_000            # bees eaten per tit, as a share of a 70,000-bee colony
R_PREY = 0.261                   # colony growth rate used in the predator-prey table

# share of U.S. land: forest (predator-prey), plain (competition), plateau (dependent)
COVER = {"forest": 0.332, "plain": 0.309, "plateau": 0.239}
BEES_PER_HIVE = 70_000


def dependent_change(n_bees, rate, n_max):
    """dN1/dt: bees and flowers help each other (mutualism)."""
    return rate * n_bees * (1 - n_bees / n_max + SIGMA_1 * FLOWERS / FLOWERS_MAX)


def competition_change(n_bees, rate, n_max):
    """dN3/dt: butterflies compete with bees for nectar."""
    return rate * n_bees * (1 - n_bees / n_max - SIGMA_3 * BUTTERFLIES / BUTTERFLIES_MAX)


def predator_prey_change(n_bees, n_tits, n_max, rate=R_PREY):
    """dN5/dt: tits eat bees (logistic Lotka-Volterra, prey side)."""
    return rate * n_bees * (1 - n_bees / n_max - SIGMA_5 * n_tits / TITS_MAX)


def ensemble(sarima, n_pred_prey, n_competition, n_dependent):
    """Overall model before the random factor r(0,1): half SARIMA, half the terrain-weighted models."""
    w = COVER
    blended = (w["forest"] * n_pred_prey + w["plain"] * n_competition + w["plateau"] * n_dependent) / sum(w.values())
    return 0.5 * sarima + 0.5 * blended


def bees_per_hive(overall, sarima):
    """Scale a standard 70,000-bee hive by the ensemble / SARIMA ratio (paper Table 7)."""
    return BEES_PER_HIVE * overall / sarima


@dataclass
class Quarter:
    n_bees: float   # colonies at the start of the quarter
    rate: float     # natural growth rate that quarter
    n_max: float    # maximum colonies
    n_tits: float   # predator population
    sarima: float   # SARIMA forecast


# Inputs as printed in the paper (Tables 3-6)
PAPER_QUARTERS = [
    Quarter(3_173_390, 0.06, 3_429_990, 59_632_800, 3_245_285),
    Quarter(3_091_790, 0.03, 4_006_490, 58_320_000, 3_874_182),
    Quarter(2_875_770, 0.13, 3_509_730, 62_745_700, 3_382_742),
    Quarter(2_921_590, 0.20, 3_844_690, 61_548_900, 3_490_374),
]


def run(quarters=PAPER_QUARTERS):
    rows = []
    for q in quarters:
        n1 = q.n_bees + dependent_change(q.n_bees, q.rate, q.n_max)
        n3 = q.n_bees + competition_change(q.n_bees, q.rate, q.n_max)
        n5 = q.n_bees + predator_prey_change(q.n_bees, q.n_tits, q.n_max)
        overall = ensemble(q.sarima, n5, n3, n1)
        rows.append({"N1": n1, "N3": n3, "N5": n5, "overall": overall, "per_hive": bees_per_hive(overall, q.sarima)})
    return rows


if __name__ == "__main__":
    print("%-8s %12s %12s %12s %14s %10s" % ("quarter", "dependent", "competition", "pred-prey", "overall*r", "per hive*r"))
    for i, r in enumerate(run(), 1):
        print("%-8s %12.0f %12.0f %12.0f %14.0f %10.0f" % ("Q%d" % i, r["N1"], r["N3"], r["N5"], r["overall"], r["per_hive"]))
