from dataclasses import dataclass, field
from typing import Dict, List

@dataclass(frozen=True)
class ClientProfile:
    client_id: str
    risk_score: int                 # 1 (conservative) to 10 (aggressive)
    max_equity: float
    min_cash: float
    max_monthly_turnover: float
    prohibited_assets: tuple[str, ...] = ()

@dataclass
class Portfolio:
    client_id: str
    cash_value: float
    holdings: Dict[str, float] = field(default_factory=dict)
    history: List[float] = field(default_factory=list)

    def total_value(self) -> float:
        return self.cash_value + sum(self.holdings.values())

    def weights(self) -> Dict[str, float]:
        total = self.total_value()
        if total <= 0:
            return {"CASH": 1.0}
        result = {asset: value / total for asset, value in self.holdings.items()}
        result["CASH"] = self.cash_value / total
        return result
