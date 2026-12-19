"""Gradient boosting with XGBoost, falling back to scikit-learn when XGBoost isn't installed.

    from common.boost import make_booster, BOOSTER_NAME
    model = make_booster("regressor", n_estimators=300, max_depth=4, learning_rate=0.05)

XGBoost is the tool the course teaches. `pip install xgboost` (or use Colab, where it is pre-installed).
If the import fails, you get sklearn's GradientBoosting*, which uses the same idea
(each new tree fixes the mistakes of the trees before it), so the code still runs.
Numbers will differ a little between the two, so always say which one you used.
"""
try:
    from xgboost import XGBRegressor, XGBClassifier
    HAVE_XGB = True
except ImportError:  # no internet / not installed
    HAVE_XGB = False
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier

BOOSTER_NAME = "XGBoost" if HAVE_XGB else "sklearn GradientBoosting (XGBoost not installed)"


def make_booster(kind="regressor", n_estimators=300, max_depth=4, learning_rate=0.1, random_state=42, **extra):
    """Same three key settings either way: number of trees, depth, learning rate."""
    if HAVE_XGB:
        cls = XGBRegressor if kind == "regressor" else XGBClassifier
        return cls(n_estimators=n_estimators, max_depth=max_depth, learning_rate=learning_rate,
                   random_state=random_state, n_jobs=1, **extra)
    cls = GradientBoostingRegressor if kind == "regressor" else GradientBoostingClassifier
    return cls(n_estimators=n_estimators, max_depth=max_depth, learning_rate=learning_rate, random_state=random_state)
