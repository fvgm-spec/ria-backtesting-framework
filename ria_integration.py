"""
RIA Backtesting Integration
Integration with existing RIA data infrastructure
"""

import os
import pandas as pd
from typing import List, Dict
import logging

class RIADataIntegration:
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(__file__), 'data')
        
    def load_advisor_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Load advisor data from CSV file"""
        try:
            df = pd.read_csv(os.path.join(self.data_path, 'advisor_profiles.csv'))
            df['date_updated'] = pd.to_datetime(df['date_updated'])
            
            # Filter by date range
            mask = (df['date_updated'] >= start_date) & (df['date_updated'] <= end_date)
            return df.loc[mask].sort_values('date_updated')
        except Exception as e:
            logging.warning(f"Could not load advisor data: {e}")
            return self._generate_mock_advisor_data(start_date, end_date)
    
    def load_market_data_from_bq(self, symbols: List[str], start_date: str, end_date: str) -> pd.DataFrame:
        """Load market data from CSV file"""
        try:
            df = pd.read_csv(os.path.join(self.data_path, 'daily_prices.csv'))
            df['date'] = pd.to_datetime(df['date'])
            
            # Filter by symbols and date range
            symbol_mask = df['symbol'].isin(symbols)
            date_mask = (df['date'] >= start_date) & (df['date'] <= end_date)
            return df.loc[symbol_mask & date_mask].sort_values(['date', 'symbol'])
        except Exception as e:
            logging.warning(f"Could not load market data: {e}")
            return self._generate_mock_market_data(symbols, start_date, end_date)
    
    def save_backtest_results(self, results: Dict, strategy_name: str, table_name: str = "backtest_results"):
        """Save backtest results to CSV file"""
        results_data = {
            'strategy_name': strategy_name,
            'run_date': pd.Timestamp.now(),
            'total_return': results['metrics']['total_return'],
            'sharpe_ratio': results['metrics']['sharpe_ratio'],
            'max_drawdown': results['metrics']['max_drawdown'],
            'final_value': results['metrics']['final_value'],
            'num_trades': len(results['trades'])
        }
        
        df = pd.DataFrame([results_data])
        csv_path = os.path.join(self.data_path, f'{table_name}.csv')
        
        try:
            # Append to existing CSV or create new one
            if os.path.exists(csv_path):
                df.to_csv(csv_path, mode='a', header=False, index=False)
            else:
                df.to_csv(csv_path, index=False)
            logging.info(f"Saved backtest results to {csv_path}")
        except Exception as e:
            logging.error(f"Failed to save backtest results: {e}")
    
    def load_sec_filings_data(self, cik_list: List[str], start_date: str, end_date: str) -> pd.DataFrame:
        """Load SEC filings data from CSV file"""
        try:
            df = pd.read_csv(os.path.join(self.data_path, 'financial_statements.csv'))
            df['filing_date'] = pd.to_datetime(df['filing_date'])
            
            # Filter by CIK and date range
            cik_mask = df['cik'].astype(str).str.zfill(10).isin([str(cik).zfill(10) for cik in cik_list])
            date_mask = (df['filing_date'] >= start_date) & (df['filing_date'] <= end_date)
            return df.loc[cik_mask & date_mask].sort_values('filing_date')
        except Exception as e:
            logging.warning(f"Could not load SEC data: {e}")
            return pd.DataFrame()
    
    def _generate_mock_advisor_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Generate mock advisor data for testing"""
        import numpy as np
        
        dates = pd.date_range(start_date, end_date, freq='D')
        advisors = ['ADV001', 'ADV002', 'ADV003', 'ADV004', 'ADV005']
        
        data = []
        for advisor in advisors:
            for date in dates[::30]:  # Monthly data
                data.append({
                    'advisor_id': advisor,
                    'firm_name': f'Firm {advisor}',
                    'aum': np.random.uniform(10000000, 100000000),
                    'performance_score': np.random.uniform(0.5, 1.0),
                    'risk_rating': np.random.choice(['Low', 'Medium', 'High']),
                    'date_updated': date
                })
        
        return pd.DataFrame(data)
    
    def _generate_mock_market_data(self, symbols: List[str], start_date: str, end_date: str) -> pd.DataFrame:
        """Generate mock market data for testing"""
        import numpy as np
        
        dates = pd.date_range(start_date, end_date, freq='D')
        data = []
        
        for symbol in symbols:
            price = 100  # Starting price
            for date in dates:
                # Random walk with slight upward bias
                price_change = np.random.normal(0.001, 0.02)  # 0.1% daily return, 2% volatility
                price *= (1 + price_change)
                
                high = price * (1 + abs(np.random.normal(0, 0.01)))
                low = price * (1 - abs(np.random.normal(0, 0.01)))
                volume = np.random.randint(100000, 1000000)
                
                data.append({
                    'date': date,
                    'symbol': symbol,
                    'open_price': price,
                    'high_price': high,
                    'low_price': low,
                    'close_price': price,
                    'volume': volume,
                    'adjusted_close': price
                })
        
        return pd.DataFrame(data)

class BacktestOrchestrator:
    """Orchestrate backtesting workflows with RIA infrastructure"""
    
    def __init__(self):
        self.data_integration = RIADataIntegration()
        
    def run_advisor_performance_backtest(self, advisor_ids: List[str], start_date: str, end_date: str):
        """Run backtest based on advisor recommendations"""
        # Load advisor data
        advisor_data = self.data_integration.load_advisor_data(start_date, end_date)
        
        # Load market data for advisor holdings
        symbols = ['SPY', 'QQQ', 'IWM', 'VTI', 'BND']  # Common ETFs
        market_data = self.data_integration.load_market_data_from_bq(symbols, start_date, end_date)
        
        # Run backtest for each advisor strategy
        results = {}
        for advisor_id in advisor_ids:
            advisor_info = advisor_data[advisor_data['advisor_id'] == advisor_id]
            if not advisor_info.empty:
                # Create strategy based on advisor profile
                strategy_results = self._create_advisor_strategy(advisor_info, market_data)
                results[advisor_id] = strategy_results
                
                # Save results
                self.data_integration.save_backtest_results(
                    strategy_results, 
                    f"advisor_{advisor_id}",
                    "advisor_backtest_results"
                )
        
        return results
    
    def _create_advisor_strategy(self, advisor_info: pd.DataFrame, market_data: pd.DataFrame):
        """Create trading strategy based on advisor profile"""
        from backtest_engine import BacktestEngine
        
        # Simple strategy based on advisor risk rating
        risk_rating = advisor_info.iloc[0]['risk_rating']
        
        def advisor_strategy(day_data, positions, capital):
            signals = []
            
            if risk_rating == 'Low':
                # Conservative: mostly bonds and large-cap stocks
                bond_symbols = ['BND']
                equity_symbols = ['SPY', 'VTI']
                target_equity_pct = 0.4
            elif risk_rating == 'Medium':
                # Balanced approach
                bond_symbols = ['BND']
                equity_symbols = ['SPY', 'QQQ', 'VTI']
                target_equity_pct = 0.6
            else:  # High risk
                # Aggressive: growth stocks and small caps
                bond_symbols = []
                equity_symbols = ['QQQ', 'IWM']
                target_equity_pct = 0.8
            
            # Simple rebalancing logic
            for _, row in day_data.iterrows():
                symbol = row['symbol']
                price = row['close_price']
                
                if symbol in equity_symbols and capital > price * 10:
                    signals.append({
                        'symbol': symbol,
                        'quantity': 10,
                        'price': price
                    })
            
            return signals
        
        engine = BacktestEngine(initial_capital=100000)
        return engine.run_backtest(advisor_strategy, market_data)
