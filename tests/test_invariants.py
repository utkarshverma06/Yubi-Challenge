from src.models import ClientProfile, Portfolio
from src.agents import ComplianceAgent, ExecutionAgent, TradeDecision
from src.simulation import run_simulation

def profile(**kwargs):
    base = dict(client_id="T-1", risk_score=5, max_equity=0.60,
                min_cash=0.10, max_monthly_turnover=1.0,
                prohibited_assets=())
    base.update(kwargs)
    return ClientProfile(**base)

def test_valid_allocation_approved():
    p = Portfolio("T-1", 1000.0, {})
    target = {"EQUITY": 0.4, "BOND": 0.3, "GOLD": 0.1, "CASH": 0.2}
    d = ComplianceAgent().validate(profile(), p, target)
    assert d.approved

def test_prohibited_asset_rejected():
    p = Portfolio("T-1", 1000.0, {})
    target = {"EQUITY": 0.4, "BOND": 0.3, "GOLD": 0.1, "CASH": 0.2}
    d = ComplianceAgent().validate(profile(prohibited_assets=("GOLD",)), p, target)
    assert not d.approved
    assert "Prohibited" in d.reason

def test_cash_floor_rejected():
    p = Portfolio("T-1", 1000.0, {})
    target = {"EQUITY": 0.5, "BOND": 0.4, "GOLD": 0.1, "CASH": 0.0}
    d = ComplianceAgent().validate(profile(), p, target)
    assert not d.approved

def test_rejected_trade_does_not_change_portfolio():
    p = Portfolio("T-1", 1000.0, {"BOND": 500.0})
    before = (p.cash_value, dict(p.holdings))
    d = TradeDecision(False, {"EQUITY": 1.0}, "Rejected")
    assert not ExecutionAgent().execute(p, d)
    assert (p.cash_value, p.holdings) == before

def test_simulation_covers_50_accounts_and_24_months():
    metrics, audit, portfolios, market = run_simulation()
    assert len(metrics) == 50
    assert len(audit) == 50 * 24
    assert len(market) == 24
    assert all(len(p.history) == 25 for p in portfolios.values())

def test_simulation_is_deterministic():
    a, _, _, _ = run_simulation()
    b, _, _, _ = run_simulation()
    assert a.equals(b)
