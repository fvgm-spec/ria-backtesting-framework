"""
Example: Running RIA Backtesting Framework
Demonstrates how to use the backtesting system with RIA data
"""

from advisor_strategy_tests import AdvisorStrategyBacktest
from performance_metrics import PerformanceAnalyzer
from ria_integration import BacktestOrchestrator
from backtest_engine import BacktestEngine


def main():
    print("🚀 RIA Backtesting Framework Demo")
    print("=" * 50)
    
    # 1. Basic Strategy Comparison
    print("\n1. Running Basic Strategy Comparison...")
    advisor_bt = AdvisorStrategyBacktest()
    
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA']
    start_date = '2023-01-01'
    end_date = '2024-01-01'
    
    strategy_results = advisor_bt.run_advisor_comparison(symbols, start_date, end_date)
    
    # 2. Performance Analysis
    print("\n2. Generating Performance Reports...")
    analyzer = PerformanceAnalyzer()
    
    for strategy_name, results in strategy_results.items():
        report = analyzer.generate_performance_report(results, strategy_name)
        
        print(f"\n📊 {strategy_name.upper()} STRATEGY REPORT")
        print(f"Total Return: {report['returns_metrics']['total_return']:.2%}")
        print(f"Sharpe Ratio: {report['returns_metrics']['sharpe_ratio']:.2f}")
        print(f"Max Drawdown: {report['drawdown_metrics']['max_drawdown']:.2%}")
        print(f"Total Trades: {report['trade_analysis']['total_trades']}")
        
        # Generate performance plot
        # analyzer.plot_performance(results, strategy_name, f"plots/{strategy_name}_performance.png")
    
    # 3. RIA Integration Example
    print("\n3. Running RIA-Integrated Backtest...")
    orchestrator = BacktestOrchestrator()
    
    # Example advisor IDs (these would come from your actual advisor database)
    advisor_ids = ['ADV001', 'ADV002', 'ADV003']
    
    try:
        advisor_results = orchestrator.run_advisor_performance_backtest(
            advisor_ids, 
            start_date, 
            end_date
        )
        
        print(f"✅ Completed backtests for {len(advisor_results)} advisors")
        for advisor_id, results in advisor_results.items():
            print(f"Advisor {advisor_id}: {results['metrics']['total_return']:.2%} return")
            
    except Exception as e:
        print(f"⚠️ RIA integration demo failed (expected in dev): {e}")
    
    # 4. Custom Strategy Example
    print("\n4. Running Custom Strategy...")
    
    def custom_tech_strategy(market_data, positions, capital):
        """Custom strategy focusing on tech stocks"""
        signals = []
        tech_symbols = ['AAPL', 'GOOGL', 'MSFT', 'NVDA']
        
        for _, row in market_data.iterrows():
            symbol = row['symbol']
            price = row['close_price']
            
            if symbol in tech_symbols:
                # Simple momentum: buy if we don't have position
                if symbol not in positions or positions[symbol] == 0:
                    if capital > price * 25:
                        signals.append({
                            'symbol': symbol,
                            'quantity': 25,
                            'price': price
                        })
        
        return signals
    
    engine = BacktestEngine(initial_capital=100000)
    market_data = engine.load_market_data(symbols, start_date, end_date)
    custom_results = engine.run_backtest(custom_tech_strategy, market_data)
    
    print(f"Custom Tech Strategy Results:")
    print(f"Total Return: {custom_results['metrics']['total_return']:.2%}")
    print(f"Sharpe Ratio: {custom_results['metrics']['sharpe_ratio']:.2f}")
    
    print("\n🎉 Backtesting Demo Complete!")
    print("\nNext Steps:")
    print("1. Integrate with your actual market data sources")
    print("2. Connect to AlloyDB for advisor data")
    print("3. Set up automated backtesting with Airflow")
    print("4. Create Cloud Run API for backtesting services")
    print("5. Build dashboard for backtest results visualization")


if __name__ == "__main__":
    main()
