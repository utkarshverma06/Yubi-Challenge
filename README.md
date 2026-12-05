# Aegis — Autonomous Portfolio Management System

Academic simulation for Yubi Engineering Campus Challenge, Problem 5.

Aegis simulates 50 distinct client portfolios over 24 monthly periods (two years).
Specialized agents propose allocations, assess risk, validate compliance, execute
approved trades, and record an auditable history.

## Requirements
- Python 3.12+
- Docker (optional)

## One-command execution
From the repository root:

```bash
make run
```

Or directly:

```bash
python -m pip install -r requirements.txt
python -m src.main
```

The simulation uses a fixed random seed and synthetic monthly returns. It does not
connect to a broker or place real trades.

## Tests

```bash
make test
```

## Architecture / execution flow
1. `ClientFactory` creates 50 investors with different risk profiles and restrictions.
2. `MarketSimulator` produces reproducible monthly returns for EQUITY, BOND, GOLD and CASH.
3. `PortfolioManagerAgent` proposes a target allocation using the client's risk profile
   and recent market estimates.
4. `RiskManagerAgent` checks projected volatility and drawdown-related constraints.
5. `ComplianceAgent` validates suitability, prohibited assets, allocation bounds,
   cash minimums and turnover limits before any order is accepted.
6. `ExecutionAgent` applies only approved trades and records fills.
7. `MonitoringAgent` calculates performance and emits monthly audit records.

## Design guarantees
- No execution path bypasses pre-trade compliance.
- Weights are non-negative and sum to 1 within numerical tolerance.
- Client-specific maximum equity exposure, minimum cash, prohibited assets and
  turnover limits are enforced.
- Rejected orders do not alter the portfolio.
- Simulation is deterministic for a fixed seed.

## Configuration
See `src/config.py`. The defaults create 50 accounts and simulate 24 months.
This is a research prototype, not investment advice or a production trading system.
