"""Convert a probability of default (PD) into a 300-850 score and a risk tier."""
import math

import numpy as np

# Scaling assumptions (docs/assumptions.md): 600 points at 5:1 good-to-bad odds, 50 points to double the odds.
BASE_SCORE = 600
BASE_ODDS = 5.0
PDO = 50.0
SCORE_MIN, SCORE_MAX = 300, 850
PD_FLOOR, PD_CEIL = 1e-4, 1 - 1e-4          # keeps the log finite when a model returns exactly 0 or 1

# (upper PD limit, tier name), checked in order
TIER_BANDS = ((0.08, "Low risk"), (0.17, "Moderate risk"), (0.30, "High risk"), (1.01, "Very high risk"))


def pd_to_score(pd_values):
    """PD (a number or an array between 0 and 1) to an integer score between 300 and 850."""
    p = np.clip(np.asarray(pd_values, dtype=float), PD_FLOOR, PD_CEIL)
    score = BASE_SCORE + (PDO / math.log(2)) * np.log(((1 - p) / p) / BASE_ODDS)
    out = np.clip(np.rint(score), SCORE_MIN, SCORE_MAX).astype(int)
    return int(out) if out.ndim == 0 else out


def score_to_pd(score):
    """Inverse of pd_to_score (before rounding and clipping)."""
    odds_good = BASE_ODDS * np.exp((np.asarray(score, dtype=float) - BASE_SCORE) * math.log(2) / PDO)
    return 1.0 / (1.0 + odds_good)


def risk_tier(pd_value):
    """Name of the risk tier for one PD."""
    p = float(pd_value)
    for upper, name in TIER_BANDS:
        if p < upper:
            return name
    return TIER_BANDS[-1][1]


if __name__ == "__main__":
    print(f"{'PD':>6} {'score':>6}  tier")
    for p in (0.02, 0.05, 0.08, 0.12, 0.167, 0.25, 0.38, 0.50, 0.80):
        print(f"{p:6.1%} {pd_to_score(p):6d}  {risk_tier(p)}")