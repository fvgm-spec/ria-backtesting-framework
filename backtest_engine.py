"""
RIA Backtesting Engine
Core backtesting functionality for advisor strategies and portfolio performance
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class BacktestEngine:
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}
        self.trades = []
        self.performance_history = []
        
    def load_market_data(self, symbols: List[str], start_date: str, end_date: str) -> pd.DataFrame:
        """Load market data from CSV file"""
        import os
        try:
            data_path = os.path.join(os.path.dirname(__file__), 'data')
            df = pd.read_csv(os.path.join(data_path, 'daily_prices.csv'))
            df['date'] = pd.to_datetime(df['date'])
            
            # Filter by symbols and date range
            symbol_mask = df['symbol'].isin(symbols)
            date_mask = (df['date'] >= start_date) & (df['date'] <= end_date)
            return df.loc[symbol_mask & date_mask].sort_values(['date', 'symbol'])
        except Exception as e:
            # Fallback to mock data
            dates = pd.date_range(start_date, end_date, freq='D')
            data = []
            for symbol in symbols:
                for date in dates:
                    data.append({
                        'date': date,
                        'symbol': symbol,
                        'close_price': 100 + np.random.randn() * 10,
                        'volume': np.random.randint(1000, 10000)
                    })
            return pd.DataFrame(data)
    
    def execute_trade(self, symbol: str, quantity: int, price: float, date: datetime):
        """Execute a trade and update portfolio"""
        trade_value = quantity * price
        
        if quantity > 0:  # Buy
            if trade_value <= self.current_capital:
                self.current_capital -= trade_value
                self.positions[symbol] = self.positions.get(symbol, 0) + quantity
                self.trades.append({
                    'date': date,
                    'symbol': symbol,
                    'quantity': quantity,
                    'price': price,
                    'type': 'BUY',
                    'value': trade_value
                })
        else:  # Sell
            if symbol in self.positions and self.positions[symbol] >= abs(quantity):
                self.current_capital += abs(trade_value)
                self.positions[symbol] -= abs(quantity)
                self.trades.append({
                    'date': date,
                    'symbol': symbol,
                    'quantity': quantity,
                    'price': price,
                    'type': 'SELL',
                    'value': abs(trade_value)
                })
    
    def calculate_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        """Calculate current portfolio value"""
        portfolio_value = self.current_capital
        for symbol, quantity in self.positions.items():
            if symbol in current_prices:
                portfolio_value += quantity * current_prices[symbol]
        return portfolio_value
    
    def run_backtest(self, strategy_func, market_data: pd.DataFrame) -> Dict:
        """Run backtest with given strategy"""
        results = {
            'trades': [],
            'daily_returns': [],
            'portfolio_values': [],
            'metrics': {}
        }
        
        dates = sorted(market_data['date'].unique())
        
        for date in dates:
            day_data = market_data[market_data['date'] == date]
            current_prices = dict(zip(day_data['symbol'], day_data['close_price']))
            
            # Execute strategy
            signals = strategy_func(day_data, self.positions, self.current_capital)
            
            # Execute trades based on signals
            for signal in signals:
                self.execute_trade(
                    signal['symbol'],
                    signal['quantity'],
                    signal['price'],
                    date
                )
            
            # Record portfolio value
            portfolio_value = self.calculate_portfolio_value(current_prices)
            results['portfolio_values'].append({
                'date': date,
                'value': portfolio_value
            })
        
        results['trades'] = self.trades
        results['metrics'] = self._calculate_metrics(results['portfolio_values'])
        
        return results
    
    def _calculate_metrics(self, portfolio_values: List[Dict]) -> Dict:
        """Calculate performance metrics"""
        values = [pv['value'] for pv in portfolio_values]
        returns = np.diff(values) / values[:-1]
        
        total_return = (values[-1] - self.initial_capital) / self.initial_capital
        annualized_return = (1 + total_return) ** (252 / len(values)) - 1
        volatility = np.std(returns) * np.sqrt(252)
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        max_drawdown = 0
        peak = values[0]
        for value in values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'final_value': values[-1]
        }
