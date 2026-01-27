MSFT Technical Agent Trade Note (as of 2026-01-27)

Assumptions
- Data: daily OHLCV (10y) via yfinance
- Execution: decisions computed on day t, applied from day t+1 (1-day lag)
- Transaction cost: 0.001 per unit turnover (single-side)
- Position sizing: volatility targeting (target vol 0.15, max weight 1.0)
- Rebalance mode: Weekly

Latest signals
- Close: 481.14
- MA(200): 485.00
- RSI(14): 55.75
- MACD histogram: 1.3656
- Vol (ann.): 0.2415
- Recommended position (0-1): 0.00

Backtest performance (net of costs)
- CAGR: -0.56%
- Sharpe: -0.04
- Max Drawdown: -27.10%
- Hit Rate (held days): 0.53
- Avg Exposure: 0.16
- Annual Turnover: 7.02

Benchmark comparison (Buy & Hold)
- Buy&Hold CAGR: 24.36%, Sharpe: 0.97, MaxDD: -37.15%
- Strategy  CAGR: -0.56%, Sharpe: -0.04, MaxDD: -27.10%
- Turnover: 7.02, Avg exposure: 0.16

Notes / Limitations
- Single-asset backtest; simplified transaction cost model; no slippage modelling.
- Indicators are computed on Close; returns are based on Adj Close.
