# RIA Backtesting Framework

A comprehensive backtesting framework for advisor strategies and portfolio performance analysis.

## Overview

This framework provides tools for backtesting investment strategies using historical market data, advisor profiles, and SEC filings data. It's designed to work with CSV data files for local development and testing.

## Architecture

### Core Components

- **BacktestEngine** (`backtest_engine.py`) - Core backtesting logic and portfolio management
- **RIADataIntegration** (`ria_integration.py`) - Data loading and integration with CSV files
- **AdvisorStrategyBacktest** (`advisor_strategy_tests.py`) - Pre-built advisor strategy tests
- **PerformanceAnalyzer** (`performance_metrics.py`) - Performance metrics and analysis
- **BacktestOrchestrator** (`ria_integration.py`) - Workflow orchestration

### Data Structure

```
backtesting/
├── data/
│   ├── advisor_profiles.csv      # Advisor information and ratings
│   ├── daily_prices.csv          # Market data (OHLCV)
│   ├── financial_statements.csv  # SEC filings data
│   └── backtest_results.csv      # Saved backtest results
├── backtest_engine.py
├── ria_integration.py
├── advisor_strategy_tests.py
├── performance_metrics.py
├── example_usage.py
└── README.md
```

## Data Files

### advisor_profiles.csv
Contains advisor information with columns:
- `advisor_id`: Unique advisor identifier
- `firm_name`: Advisory firm name
- `aum`: Assets under management
- `performance_score`: Historical performance score (0-1)
- `risk_rating`: Risk tolerance (Low/Medium/High)
- `date_updated`: Last update timestamp

### daily_prices.csv
Market data with columns:
- `date`: Trading date
- `symbol`: Stock/ETF symbol
- `open_price`, `high_price`, `low_price`, `close_price`: OHLC prices
- `volume`: Trading volume
- `adjusted_close`: Dividend-adjusted closing price

### financial_statements.csv
SEC filings data with columns:
- `cik`: Company CIK identifier
- `company_name`: Company name
- `filing_date`: Filing date
- `form_type`: SEC form type (10-K, 10-Q, etc.)
- `total_assets`, `total_revenue`, `net_income`: Financial metrics
- `shares_outstanding`: Outstanding shares

## Usage

### Basic Backtesting

```python
from backtest_engine import BacktestEngine

# Initialize engine
engine = BacktestEngine(initial_capital=100000)

# Load market data
symbols = ['SPY', 'QQQ', 'VTI']
market_data = engine.load_market_data(symbols, '2024-01-01', '2024-12-31')

# Define strategy
def simple_strategy(day_data, positions, capital):
    signals = []
    for _, row in day_data.iterrows():
        if row['symbol'] == 'SPY' and capital > row['close_price'] * 10:
            signals.append({
                'symbol': 'SPY',
                'quantity': 10,
                'price': row['close_price']
            })
    return signals

# Run backtest
results = engine.run_backtest(simple_strategy, market_data)
print(f"Total Return: {results['metrics']['total_return']:.2%}")
```

### Advisor Strategy Testing

```python
from advisor_strategy_tests import AdvisorStrategyBacktest

# Run advisor comparison
advisor_bt = AdvisorStrategyBacktest()
results = advisor_bt.run_advisor_comparison(['SPY', 'QQQ'], '2024-01-01', '2024-12-31')

for strategy, result in results.items():
    print(f"{strategy}: {result['metrics']['total_return']:.2%}")
```

### RIA Integration

```python
from ria_integration import BacktestOrchestrator

# Run advisor-based backtests
orchestrator = BacktestOrchestrator()
advisor_results = orchestrator.run_advisor_performance_backtest(
    ['ADV001', 'ADV002'], '2024-01-01', '2024-12-31'
)
```

## Performance Metrics

The framework calculates comprehensive performance metrics:

- **Total Return**: Overall portfolio return
- **Annualized Return**: Yearly return rate
- **Sharpe Ratio**: Risk-adjusted return
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Volatility**: Portfolio volatility (annualized)
- **Final Value**: End portfolio value

## Strategy Development

### Custom Strategy Function

Strategy functions receive three parameters:
- `day_data`: Market data for current day
- `positions`: Current portfolio positions
- `capital`: Available cash

Return a list of trade signals:
```python
def my_strategy(day_data, positions, capital):
    signals = []
    for _, row in day_data.iterrows():
        # Strategy logic here
        signals.append({
            'symbol': row['symbol'],
            'quantity': 100,  # positive = buy, negative = sell
            'price': row['close_price']
        })
    return signals
```

## Running Examples

Execute the example script to see the framework in action:

```bash
python example_usage.py
```

This demonstrates:
1. Basic strategy comparison
2. Performance analysis
3. RIA integration
4. Custom strategy development

## Dependencies

- pandas: Data manipulation
- numpy: Numerical computations
- matplotlib: Plotting (optional)
- logging: Error handling

## Development Notes

- CSV files are used for local development
- Mock data generators provide fallback when CSV files are unavailable
- All results can be saved back to CSV for persistence
- Framework designed for easy integration with cloud data sources (BigQuery, etc.)
