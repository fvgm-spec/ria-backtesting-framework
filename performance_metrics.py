"""
Portfolio Performance Metrics
Calculate and analyze portfolio performance metrics
"""

import pandas as pd
import numpy as np
from typing import Dict, List
import matplotlib.pyplot as plt


class PerformanceAnalyzer:
    def __init__(self):
        self.benchmark_return = 0.10  # 10% annual benchmark
        
    def calculate_returns(self, portfolio_values: List[Dict]) -> pd.Series:
        """Calculate daily returns from portfolio values"""
        df = pd.DataFrame(portfolio_values)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        df['returns'] = df['value'].pct_change()
        return df['returns'].dropna()
    
    def calculate_risk_metrics(self, returns: pd.Series) -> Dict:
        """Calculate comprehensive risk metrics"""
        annual_factor = 252  # Trading days per year
        
        metrics = {
            'total_return': (1 + returns).prod() - 1,
            'annualized_return': (1 + returns.mean()) ** annual_factor - 1,
            'volatility': returns.std() * np.sqrt(annual_factor),
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis(),
            'var_95': returns.quantile(0.05),  # Value at Risk (95%)
            'cvar_95': returns[returns <= returns.quantile(0.05)].mean(),  # Conditional VaR
        }
        
        # Sharpe Ratio
        risk_free_rate = 0.02  # 2% risk-free rate
        excess_returns = returns.mean() * annual_factor - risk_free_rate
        metrics['sharpe_ratio'] = excess_returns / metrics['volatility'] if metrics['volatility'] > 0 else 0
        
        # Sortino Ratio (downside deviation)
        downside_returns = returns[returns < 0]
        downside_deviation = downside_returns.std() * np.sqrt(annual_factor)
        metrics['sortino_ratio'] = excess_returns / downside_deviation if downside_deviation > 0 else 0
        
        return metrics
    
    def calculate_drawdown_metrics(self, portfolio_values: List[Dict]) -> Dict:
        """Calculate drawdown metrics"""
        df = pd.DataFrame(portfolio_values)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        # Calculate running maximum (peak)
        df['peak'] = df['value'].expanding().max()
        
        # Calculate drawdown
        df['drawdown'] = (df['value'] - df['peak']) / df['peak']
        
        max_drawdown = df['drawdown'].min()
        
        # Calculate drawdown duration
        in_drawdown = df['drawdown'] < 0
        drawdown_periods = []
        start_idx = None
        
        for i, is_dd in enumerate(in_drawdown):
            if is_dd and start_idx is None:
                start_idx = i
            elif not is_dd and start_idx is not None:
                drawdown_periods.append(i - start_idx)
                start_idx = None
        
        avg_drawdown_duration = np.mean(drawdown_periods) if drawdown_periods else 0
        max_drawdown_duration = max(drawdown_periods) if drawdown_periods else 0
        
        return {
            'max_drawdown': max_drawdown,
            'avg_drawdown_duration': avg_drawdown_duration,
            'max_drawdown_duration': max_drawdown_duration,
            'recovery_factor': abs(df['value'].iloc[-1] - df['value'].iloc[0]) / abs(max_drawdown * df['peak'].iloc[-1]) if max_drawdown != 0 else float('inf')
        }
    
    def compare_to_benchmark(self, returns: pd.Series, benchmark_returns: pd.Series = None) -> Dict:
        """Compare portfolio performance to benchmark"""
        if benchmark_returns is None:
            # Create synthetic benchmark returns
            benchmark_returns = pd.Series(
                np.random.normal(self.benchmark_return/252, 0.15/np.sqrt(252), len(returns)),
                index=returns.index
            )
        
        # Calculate tracking metrics
        excess_returns = returns - benchmark_returns
        tracking_error = excess_returns.std() * np.sqrt(252)
        information_ratio = excess_returns.mean() * 252 / tracking_error if tracking_error > 0 else 0
        
        # Beta calculation
        covariance = np.cov(returns, benchmark_returns)[0][1]
        benchmark_variance = np.var(benchmark_returns)
        beta = covariance / benchmark_variance if benchmark_variance > 0 else 1
        
        # Alpha calculation (Jensen's Alpha)
        risk_free_rate = 0.02
        portfolio_return = returns.mean() * 252
        benchmark_return = benchmark_returns.mean() * 252
        alpha = portfolio_return - (risk_free_rate + beta * (benchmark_return - risk_free_rate))
        
        return {
            'alpha': alpha,
            'beta': beta,
            'tracking_error': tracking_error,
            'information_ratio': information_ratio,
            'correlation': returns.corr(benchmark_returns)
        }
    
    def generate_performance_report(self, backtest_results: Dict, strategy_name: str) -> Dict:
        """Generate comprehensive performance report"""
        portfolio_values = backtest_results['portfolio_values']
        returns = self.calculate_returns(portfolio_values)
        
        report = {
            'strategy_name': strategy_name,
            'period': {
                'start_date': portfolio_values[0]['date'],
                'end_date': portfolio_values[-1]['date'],
                'total_days': len(portfolio_values)
            },
            'returns_metrics': self.calculate_risk_metrics(returns),
            'drawdown_metrics': self.calculate_drawdown_metrics(portfolio_values),
            'benchmark_comparison': self.compare_to_benchmark(returns),
            'trade_analysis': self.analyze_trades(backtest_results['trades'])
        }
        
        return report
    
    def analyze_trades(self, trades: List[Dict]) -> Dict:
        """Analyze trading activity"""
        if not trades:
            return {'total_trades': 0}
        
        df = pd.DataFrame(trades)
        
        buy_trades = df[df['type'] == 'BUY']
        sell_trades = df[df['type'] == 'SELL']
        
        return {
            'total_trades': len(trades),
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'avg_trade_size': df['value'].mean(),
            'largest_trade': df['value'].max(),
            'smallest_trade': df['value'].min(),
            'trading_frequency': len(trades) / len(df['date'].unique()) if len(df['date'].unique()) > 0 else 0
        }
    
    def plot_performance(self, backtest_results: Dict, strategy_name: str, save_path: str = None):
        """Plot portfolio performance"""
        portfolio_values = backtest_results['portfolio_values']
        df = pd.DataFrame(portfolio_values)
        df['date'] = pd.to_datetime(df['date'])
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Portfolio value over time
        ax1.plot(df['date'], df['value'])
        ax1.set_title(f'{strategy_name} - Portfolio Value')
        ax1.set_ylabel('Portfolio Value ($)')
        
        # Returns distribution
        returns = self.calculate_returns(portfolio_values)
        ax2.hist(returns, bins=50, alpha=0.7)
        ax2.set_title('Returns Distribution')
        ax2.set_xlabel('Daily Returns')
        
        # Drawdown
        df['peak'] = df['value'].expanding().max()
        df['drawdown'] = (df['value'] - df['peak']) / df['peak']
        ax3.fill_between(df['date'], df['drawdown'], 0, alpha=0.3, color='red')
        ax3.set_title('Drawdown')
        ax3.set_ylabel('Drawdown (%)')
        
        # Rolling Sharpe Ratio
        rolling_returns = returns.rolling(window=30)
        rolling_sharpe = rolling_returns.mean() / rolling_returns.std() * np.sqrt(252)
        ax4.plot(df['date'][30:], rolling_sharpe.dropna())
        ax4.set_title('Rolling 30-Day Sharpe Ratio')
        ax4.set_ylabel('Sharpe Ratio')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
        else:
            plt.show()
        
        return fig
