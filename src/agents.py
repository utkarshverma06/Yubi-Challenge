from dataclasses import dataclass
from typing import Dict
import numpy as np
from .config import ASSETS
from .models import ClientProfile, Portfolio

@dataclass
class TradeDecision:
    approved: bool
    target_weights: Dict[str, float]
    reason: str
    turnover: float = 0.0

class PortfolioManagerAgent:
    def propose(self, client: ClientProfile, recent_returns) -> Dict[str, float]:
        # Transparent baseline policy: risk score controls equity/gold/bond mix.
        equity = min(client.max_equity, 0.10 + 0.075 * client.risk_score)
        equity = max(0.0, equity)
        gold = min(0.15, 0.04 + 0.008 * client.risk_score)
        bond = max(0.0, 1.0 - equity - gold - client.min_cash)
        cash = client.min_cash
        weights = {"EQUITY": equity, "BOND": bond, "GOLD": gold, "CASH": cash}

        # Small momentum adjustment; bounded and normalized before compliance.
        if recent_returns is not None and len(recent_returns) >= 3:
            momentum = float(np.mean(recent_returns[-3:, 0]))
            shift = float(np.clip(momentum * 0.35, -0.025, 0.025))
            weights["EQUITY"] = max(0.0, weights["EQUITY"] + shift)
            weights["BOND"] = max(0.0, weights["BOND"] - shift)
        # Respect prohibited instruments in the proposal itself. Reallocate their
        # weight proportionally across permitted non-cash assets.
        for asset in client.prohibited_assets:
            removed = weights.get(asset, 0.0)
            weights[asset] = 0.0
            permitted = [a for a in ("EQUITY", "BOND", "GOLD")
                         if a not in client.prohibited_assets]
            if permitted and removed > 0:
                base = sum(weights[a] for a in permitted)
                if base > 0:
                    for asset_name in permitted:
                        weights[asset_name] += removed * weights[asset_name] / base
                else:
                    weights["BOND"] += removed
        total = sum(weights.values())
        return {k: v / total for k, v in weights.items()}

class RiskManagerAgent:
    def assess(self, target: Dict[str, float], client: ClientProfile) -> tuple[bool, str]:
        if any(v < -1e-10 for v in target.values()):
            return False, "Negative allocation"
        if abs(sum(target.values()) - 1.0) > 1e-6:
            return False, "Weights do not sum to one"
        if target.get("EQUITY", 0.0) > client.max_equity + 1e-8:
            return False, "Equity risk limit exceeded"
        return True, "Risk checks passed"

class ComplianceAgent:
    def validate(self, client: ClientProfile, portfolio: Portfolio,
                 target: Dict[str, float]) -> TradeDecision:
        if set(target) - set(ASSETS):
            return TradeDecision(False, target, "Unknown asset")
        if any(v < -1e-10 for v in target.values()):
            return TradeDecision(False, target, "Negative allocation")
        if abs(sum(target.values()) - 1.0) > 1e-6:
            return TradeDecision(False, target, "Weights must sum to 1")
        if target.get("EQUITY", 0.0) > client.max_equity + 1e-8:
            return TradeDecision(False, target, "Maximum equity exposure exceeded")
        if target.get("CASH", 0.0) + 1e-8 < client.min_cash:
            return TradeDecision(False, target, "Minimum cash requirement violated")
        if any(target.get(asset, 0.0) > 1e-10 for asset in client.prohibited_assets):
            return TradeDecision(False, target, "Prohibited asset detected")

        old = portfolio.weights()
        turnover = 0.5 * sum(abs(target.get(a, 0.0) - old.get(a, 0.0)) for a in ASSETS)
        if turnover > client.max_monthly_turnover + 1e-8:
            return TradeDecision(False, target, "Monthly turnover limit exceeded", turnover)
        return TradeDecision(True, target, "Approved", turnover)

class ExecutionAgent:
    def execute(self, portfolio: Portfolio, decision: TradeDecision) -> bool:
        if not decision.approved:
            return False
        total = portfolio.total_value()
        new_values = {a: total * decision.target_weights.get(a, 0.0) for a in ASSETS}
        portfolio.holdings = {a: new_values[a] for a in ASSETS if a != "CASH"}
        portfolio.cash_value = new_values["CASH"]
        return True

class MonitoringAgent:
    def mark_to_market(self, portfolio: Portfolio, monthly_returns: Dict[str, float]) -> float:
        for asset, value in list(portfolio.holdings.items()):
            portfolio.holdings[asset] = value * (1.0 + monthly_returns[asset])
        # Cash earns the synthetic CASH return too.
        portfolio.cash_value *= (1.0 + monthly_returns["CASH"])
        value = portfolio.total_value()
        portfolio.history.append(value)
        return value
