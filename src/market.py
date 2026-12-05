import numpy as np
import pandas as pd
from .config import ASSETS, SEED

class MarketSimulator:
    def __init__(self, months: int, seed: int = SEED):
        self.months = months
        self.rng = np.random.default_rng(seed)

    def generate(self) -> pd.DataFrame:
        # Synthetic assumptions: monthly mean and volatility, not market forecasts.
        means = np.array([0.008, 0.004, 0.005, 0.002])
        vols = np.array([0.045, 0.012, 0.035, 0.0005])
        corr = np.array([
            [1.00, -0.10, 0.05, 0.00],
            [-0.10, 1.00, 0.10, 0.00],
            [0.05, 0.10, 1.00, 0.00],
            [0.00, 0.00, 0.00, 1.00],
        ])
        cov = np.outer(vols, vols) * corr
        returns = self.rng.multivariate_normal(means, cov, size=self.months)
        returns = np.clip(returns, -0.35, 0.25)
        return pd.DataFrame(returns, columns=ASSETS)
