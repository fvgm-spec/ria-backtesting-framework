"""
Advisor Strategy Backtesting
Test different advisor recommendation strategies
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from backtest_engine import BacktestEngine


class AdvisorStrategyBacktest:
    def __init__(self):
        self.strategies = {}
        
    def register_strategy(self, name: str, strategy_func):
        """Register a new strategy for backtesting"""
        self.strategies[name] = strategy_func
    
    def momentum_strategy(self, market_data: pd.DataFrame, positions: Dict, capital: float) -> List[Dict]:
        """Simple momentum strategy - buy winners, sell losers"""
        signals = []
        
        for _, row in market_data.iterrows():
            symbol = row['symbol']
            price = row['close_price']
            
            # Simple momentum: if price > 20-day MA, buy; if < 20-day MA, sell
            # This is simplified - in practice, you'd calculate actual moving averages
            momentum_signal = np.random.choice([-1, 0, 1], p=[0.3, 0.4, 0.3])
            
            if momentum_signal == 1 and capital > price * 100:  # Buy signal
                signals.append({
                    'symbol': symbol,
                    'quantity': 100,
                    'price': price
                })
            elif momentum_signal == -1 and symbol in positions and positions[symbol] > 0:  # Sell signal
                signals.append({
                    'symbol': symbol,
                    'quantity': -min(positions[symbol], 100),
                    'price': price
                })
        
        return signals
    
    def value_strategy(self, market_data: pd.DataFrame, positions: Dict, capital: float) -> List[Dict]:
        """Value-based strategy - buy undervalued stocks"""
        signals = []
        
        for _, row in market_data.iterrows():
            symbol = row['symbol']
            price = row['close_price']
            
            # Simple value signal (in practice, use P/E, P/B ratios, etc.)
            value_signal = np.random.choice([-1, 0, 1], p=[0.2, 0.6, 0.2])
            
            if value_signal == 1 and capital > price * 50:  # Buy undervalued
                signals.append({
                    'symbol': symbol,
                    'quantity': 50,
                    'price': price
                })
            elif value_signal == -1 and symbol in positions and positions[symbol] > 0:  # Sell overvalued
                signals.append({
                    'symbol': symbol,
                    'quantity': -min(positions[symbol], 50),
                    'price': price
                })
        
        return signals
    
    def balanced_strategy(self, market_data: pd.DataFrame, positions: Dict, capital: float) -> List[Dict]:
        """Balanced portfolio strategy - maintain target allocations"""
        signals = []
        target_allocation = 0.6  # 60% stocks, 40% cash
        
        # Calculate current stock allocation
        total_value = capital
        for symbol in positions:
            stock_data = market_data[market_data['symbol'] == symbol]
            if not stock_data.empty:
                total_value += positions[symbol] * stock_data.iloc[0]['close_price']
        
        current_stock_value = total_value - capital
        current_allocation = current_stock_value / total_value if total_value > 0 else 0
        
        # Rebalance if allocation drifts too far
        if current_allocation < target_allocation - 0.05:  # Need to buy more stocks
            buy_amount = (target_allocation - current_allocation) * total_value
            for _, row in market_data.iterrows():
                symbol = row['symbol']
                price = row['close_price']
                quantity = int(buy_amount / (len(market_data) * price))
                if quantity > 0 and capital > quantity * price:
                    signals.append({
                        'symbol': symbol,
                        'quantity': quantity,
                        'price': price
                    })
                    break
        
        elif current_allocation > target_allocation + 0.05:  # Need to sell stocks
            for symbol in positions:
                if positions[symbol] > 0:
                    stock_data = market_data[market_data['symbol'] == symbol]
                    if not stock_data.empty:
                        price = stock_data.iloc[0]['close_price']
                        sell_quantity = min(positions[symbol], int(positions[symbol] * 0.1))
                        signals.append({
                            'symbol': symbol,
                            'quantity': -sell_quantity,
                            'price': price
                        })
        
        return signals
    
    def run_advisor_comparison(self, symbols: List[str], start_date: str, end_date: str) -> Dict:
        """Compare different advisor strategies"""
        results = {}
        
        # Register strategies
        self.register_strategy('momentum', self.momentum_strategy)
        self.register_strategy('value', self.value_strategy)
        self.register_strategy('balanced', self.balanced_strategy)
        
        for strategy_name, strategy_func in self.strategies.items():
            print(f"Running backtest for {strategy_name} strategy...")
            
            engine = BacktestEngine(initial_capital=100000)
            market_data = engine.load_market_data(symbols, start_date, end_date)
            
            backtest_results = engine.run_backtest(strategy_func, market_data)
            results[strategy_name] = backtest_results
            
            print(f"{strategy_name} - Total Return: {backtest_results['metrics']['total_return']:.2%}")
            print(f"{strategy_name} - Sharpe Ratio: {backtest_results['metrics']['sharpe_ratio']:.2f}")
            print(f"{strategy_name} - Max Drawdown: {backtest_results['metrics']['max_drawdown']:.2%}")
            print("-" * 50)
        
        return results

if __name__ == "__main__":
    # Example usage
    advisor_bt = AdvisorStrategyBacktest()
    
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA']
    start_date = '2023-01-01'
    end_date = '2024-01-01'
    
    results = advisor_bt.run_advisor_comparison(symbols, start_date, end_date)
    
    # Find best performing strategy
    best_strategy = max(results.keys(), key=lambda k: results[k]['metrics']['sharpe_ratio'])
    print(f"\nBest performing strategy: {best_strategy}")
    print(f"Sharpe Ratio: {results[best_strategy]['metrics']['sharpe_ratio']:.2f}")
