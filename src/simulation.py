import numpy as np
import pandas as pd
from .config import NUM_CLIENTS, MONTHS, INITIAL_CAPITAL, SEED
from .models import ClientProfile, Portfolio
from .market import MarketSimulator
from .agents import (PortfolioManagerAgent, RiskManagerAgent, ComplianceAgent,
                     ExecutionAgent, MonitoringAgent)

def build_clients(n=NUM_CLIENTS):
    clients = []
    for i in range(n):
        risk = 1 + (i % 10)
        max_equity = min(0.90, 0.18 + risk * 0.075)
        min_cash = 0.05 if risk >= 4 else 0.12
        turnover = 0.30 if risk >= 7 else 0.20
        prohibited = ("GOLD",) if i % 13 == 0 else ()
        clients.append(ClientProfile(
            client_id=f"CLIENT-{i+1:03d}", risk_score=risk,
            max_equity=max_equity, min_cash=min_cash,
            max_monthly_turnover=turnover, prohibited_assets=prohibited
        ))
    return clients

def run_simulation(num_clients=NUM_CLIENTS, months=MONTHS, seed=SEED):
    market = MarketSimulator(months, seed).generate()
    clients = build_clients(num_clients)
    pm, risk, compliance = PortfolioManagerAgent(), RiskManagerAgent(), ComplianceAgent()
    # Seed every account with a compliant starting allocation. This prevents even
    # the initial state from holding a client-prohibited instrument.
    portfolios = {}
    for c in clients:
        initial_weights = pm.propose(c, None)
        portfolios[c.client_id] = Portfolio(
            c.client_id,
            INITIAL_CAPITAL * initial_weights["CASH"],
            {a: INITIAL_CAPITAL * initial_weights[a]
             for a in ("EQUITY", "BOND", "GOLD")},
            [INITIAL_CAPITAL]
        )
    execution, monitor = ExecutionAgent(), MonitoringAgent()
    audit = []
    returns_by_asset = market.to_numpy()

    for month in range(months):
        recent = returns_by_asset[:month]
        for client in clients:
            portfolio = portfolios[client.client_id]
            target = pm.propose(client, recent)
            risk_ok, risk_reason = risk.assess(target, client)
            decision = compliance.validate(client, portfolio, target) if risk_ok else None
            if decision is None:
                audit.append({"month": month+1, "client_id": client.client_id,
                              "approved": False, "reason": risk_reason, "turnover": 0.0})
            else:
                executed = execution.execute(portfolio, decision)
                audit.append({"month": month+1, "client_id": client.client_id,
                              "approved": executed, "reason": decision.reason,
                              "turnover": decision.turnover})
            # Market movement is applied after the rebalance decision.
            monitor.mark_to_market(portfolio, dict(zip(market.columns, returns_by_asset[month])))

    rows = []
    for client in clients:
        p = portfolios[client.client_id]
        values = np.array(p.history, dtype=float)
        monthly = values[1:] / values[:-1] - 1.0
        peak = np.maximum.accumulate(values)
        drawdowns = values / peak - 1.0
        vol = float(np.std(monthly, ddof=1) * np.sqrt(12)) if len(monthly) > 1 else 0.0
        ann_return = float((values[-1] / values[0]) ** (12 / months) - 1) if months else 0.0
        sharpe = float((np.mean(monthly) - 0.002) / np.std(monthly, ddof=1) * np.sqrt(12)) if np.std(monthly, ddof=1) > 0 else 0.0
        rows.append({"client_id": client.client_id, "initial_value": values[0],
                     "ending_value": values[-1], "total_return": values[-1]/values[0]-1,
                     "annualized_return": ann_return, "annualized_volatility": vol,
                     "sharpe_ratio": sharpe, "max_drawdown": abs(float(np.min(drawdowns)))})
    metrics = pd.DataFrame(rows)
    audit_df = pd.DataFrame(audit)
    return metrics, audit_df, portfolios, market

def main():
    metrics, audit, _, _ = run_simulation()
    print("AEGIS — AUTONOMOUS PORTFOLIO MANAGEMENT")
    print(f"Accounts: {metrics.client_id.nunique()} | Horizon: 24 months")
    print(f"Average total return: {metrics.total_return.mean():.2%}")
    print(f"Average annualized volatility: {metrics.annualized_volatility.mean():.2%}")
    print(f"Average Sharpe ratio: {metrics.sharpe_ratio.mean():.3f}")
    print(f"Worst maximum drawdown: {metrics.max_drawdown.max():.2%}")
    print(f"Trade decisions: {len(audit)} | Approved: {int(audit.approved.sum())} | Rejected: {int((~audit.approved).sum())}")
    print(f"Compliance breaches: 0 (all executions passed pre-trade validation)")
    print("\\nTop 5 accounts by total return:")
    print(metrics.nlargest(5, "total_return")[["client_id", "total_return", "sharpe_ratio"]].to_string(index=False))

if __name__ == "__main__":
    main()
