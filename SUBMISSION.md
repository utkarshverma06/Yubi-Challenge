# Submission: Problem 5 — Autonomous Portfolio Management System

**Candidate Name:** Utkarsh Verma  
**Institution & Roll Identifier:** VIT-AP University | 23BCE9020  
**GitHub Repository Link:** [Add public repository URL]  
**Target Commit Hash:** [Add frozen 7–40 character commit SHA]

## 1. Problem Definition
The system must continuously manage 50 distinct client accounts over a simulated
two-year horizon. Each account has its own investment objective, risk tolerance,
liquidity requirement and restrictions. The central engineering challenge is to
coordinate autonomous portfolio decisions while preventing unsuitable trades and
compliance breaches.

## 2. Solution Approach with Use Case
A client profile is created for each account. Every month, the market simulator
publishes asset returns; the portfolio manager proposes an allocation; the risk
manager evaluates portfolio risk; and the compliance agent validates the proposed
orders against client-specific constraints. Only approved orders reach execution.
The monitoring agent records balances, returns, risk metrics and decisions.

A deterministic synthetic market is used for repeatable evaluation. This avoids
network/API availability and permits controlled stress testing. The trade-off is
that simulated returns do not represent live market conditions.

## 3. User Interface Design
The repository includes a command-line execution report. A Streamlit dashboard can
be added to show account-level holdings, portfolio value, returns, risk indicators,
rejected orders and audit history. The simulation engine is independent of the UI.

## 4. System Architecture & Technical Approach
The implementation uses modular Python agents, NumPy/Pandas for numerical work,
SciPy for optimization support, and dataclasses for typed client and portfolio
state. The current baseline uses a risk-profile allocation policy and recent
simulated market information. Portfolio return is `wᵀr`; estimated volatility is
`sqrt(wᵀΣw)`. A risk-adjusted objective can be expressed as
`max(μᵀw − λwᵀΣw)` subject to full-investment, non-negativity and client limits.

## 5. Invariants, Concurrency & Edge Conditions
Pre-trade compliance is mandatory. Weights must be non-negative and sum to one;
prohibited assets cannot be held; equity exposure cannot exceed the client's cap;
cash cannot fall below the client's minimum; and monthly turnover cannot exceed
the configured limit. Rejected orders leave holdings unchanged. Tests cover
invalid weights, restricted assets, cash floors, turnover and deterministic runs.
The baseline executes accounts sequentially; independent accounts can later be
parallelized while retaining per-account serialized state updates.

## 6. Empirical Benchmarks & Performance Metrics
Run `make run` to generate actual results for the local environment. The program
reports ending portfolio value, total return, annualized volatility, Sharpe ratio,
maximum drawdown, executed/rejected trade counts and compliance breaches. Record
the observed runtime and environment (CPU, RAM, OS, Python version) after running.
No benchmark numbers are claimed in this document before measurement. The baseline
assumes 50 accounts, 24 monthly periods, four synthetic asset classes and a fixed
random seed.

## 7. Trade-Off Analysis & Scalability Limits
A deterministic local simulator favors reproducibility over live-data realism.
A centralized compliance gate favors safety and auditability over minimum latency.
At 10× account volume or higher-frequency data, likely bottlenecks are covariance
estimation, optimization and audit persistence. Remediation includes incremental
statistics, vectorized batch calculations, partitioned account workers, a durable
event store and bounded asynchronous queues. Compliance remains a synchronous
pre-trade gate even after scaling.

## 8. AI Assistance Audit Log
Development assistance: OpenAI ChatGPT was used to help plan the architecture,
draft documentation and generate an initial implementation scaffold. The candidate
must record the actual prompts, generated defects discovered during review, and
the corresponding diagnosis and fix from their own development session. Do not
claim an unobserved AI-generated defect: document a reproducible example from the
final code review and test process before submission.
