#!/usr/bin/env python3
"""
Generate PDF documentation for RIA Backtesting Framework
"""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import os

def create_pdf_documentation():
    # Read README content
    with open('README.md', 'r') as f:
        readme_content = f.read()
    
    # Create PDF document
    doc = SimpleDocTemplate("RIA_Backtesting_Framework_Documentation.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor='#2c3e50'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor='#34495e'
    )
    
    # Build content
    content = []
    
    # Title
    content.append(Paragraph("RIA Backtesting Framework", title_style))
    content.append(Paragraph("Complete Documentation and Technical Guide", styles['Heading3']))
    content.append(Spacer(1, 20))
    
    # Framework Overview
    content.append(Paragraph("Framework Overview", heading_style))
    content.append(Paragraph("""
    The RIA Backtesting Framework is a comprehensive Python-based system for testing investment strategies 
    using historical market data. It provides modular components for data integration, strategy development, 
    performance analysis, and result visualization.
    """, styles['Normal']))
    content.append(Spacer(1, 12))
    
    # How It Works
    content.append(Paragraph("How the Framework Works", heading_style))
    content.append(Paragraph("""
    <b>Data Flow Architecture:</b><br/>
    1. <b>Data Ingestion:</b> CSV files provide market data, advisor profiles, and SEC filings<br/>
    2. <b>Strategy Definition:</b> Users define trading strategies as Python functions<br/>
    3. <b>Backtesting Engine:</b> Processes historical data day-by-day, executing trades<br/>
    4. <b>Performance Calculation:</b> Computes metrics like Sharpe ratio and drawdown<br/>
    5. <b>Result Storage:</b> Saves backtest results for analysis and comparison
    """, styles['Normal']))
    content.append(Spacer(1, 12))
    
    # Core Components
    content.append(Paragraph("Core Components", heading_style))
    content.append(Paragraph("""
    <b>BacktestEngine:</b> Core backtesting logic and portfolio management<br/>
    <b>RIADataIntegration:</b> Data loading and CSV file integration<br/>
    <b>AdvisorStrategyBacktest:</b> Pre-built advisor strategy implementations<br/>
    <b>PerformanceAnalyzer:</b> Performance metrics and analysis tools<br/>
    <b>BacktestOrchestrator:</b> Workflow orchestration and automation
    """, styles['Normal']))
    content.append(Spacer(1, 12))
    
    # Key Algorithms
    content.append(Paragraph("Key Algorithms", heading_style))
    content.append(Preformatted("""
Portfolio Valuation:
portfolio_value = cash + sum(position_i * current_price_i)

Sharpe Ratio:
sharpe = (annualized_return - risk_free_rate) / volatility

Maximum Drawdown:
max_dd = max((peak_value - current_value) / peak_value)

Annualized Return:
annual_return = (1 + total_return) ^ (252 / trading_days) - 1
    """, styles['Code']))
    content.append(Spacer(1, 12))
    
    # Usage Example
    content.append(Paragraph("Basic Usage Example", heading_style))
    content.append(Preformatted("""
from backtest_engine import BacktestEngine

# Initialize engine with starting capital
engine = BacktestEngine(initial_capital=100000)

# Load market data from CSV files
symbols = ['SPY', 'QQQ', 'VTI']
market_data = engine.load_market_data(symbols, '2024-01-01', '2024-12-31')

# Define trading strategy
def momentum_strategy(day_data, positions, capital):
    signals = []
    for _, row in day_data.iterrows():
        if row['symbol'] == 'SPY' and capital > row['close_price'] * 100:
            signals.append({
                'symbol': 'SPY',
                'quantity': 100,
                'price': row['close_price']
            })
    return signals

# Execute backtest
results = engine.run_backtest(momentum_strategy, market_data)

# Display results
print(f"Total Return: {results['metrics']['total_return']:.2%}")
print(f"Sharpe Ratio: {results['metrics']['sharpe_ratio']:.2f}")
print(f"Max Drawdown: {results['metrics']['max_drawdown']:.2%}")
    """, styles['Code']))
    content.append(Spacer(1, 12))
    
    # Data Structure
    content.append(Paragraph("Data Structure", heading_style))
    content.append(Paragraph("""
    <b>advisor_profiles.csv:</b> Advisor information, AUM, performance scores, risk ratings<br/>
    <b>daily_prices.csv:</b> OHLCV market data for stocks and ETFs<br/>
    <b>financial_statements.csv:</b> SEC filings data for fundamental analysis<br/>
    <b>backtest_results.csv:</b> Saved backtest results and performance metrics
    """, styles['Normal']))
    content.append(Spacer(1, 12))
    
    # Performance Metrics
    content.append(Paragraph("Performance Metrics", heading_style))
    content.append(Paragraph("""
    The framework calculates comprehensive performance metrics:<br/>
    • <b>Total Return:</b> Overall portfolio return percentage<br/>
    • <b>Annualized Return:</b> Yearly return rate<br/>
    • <b>Sharpe Ratio:</b> Risk-adjusted return measure<br/>
    • <b>Maximum Drawdown:</b> Largest peak-to-trough decline<br/>
    • <b>Volatility:</b> Portfolio volatility (annualized)<br/>
    • <b>Final Value:</b> End portfolio value
    """, styles['Normal']))
    content.append(Spacer(1, 12))
    
    # Strategy Development
    content.append(Paragraph("Strategy Development Guide", heading_style))
    content.append(Paragraph("""
    Strategy functions must follow this signature and return format:
    """, styles['Normal']))
    content.append(Preformatted("""
def my_strategy(day_data, positions, capital):
    '''
    Parameters:
    - day_data: DataFrame with market data for current day
    - positions: Dict of current portfolio positions
    - capital: Available cash for trading
    
    Returns:
    - List of trade signals with format:
      [{'symbol': 'SPY', 'quantity': 100, 'price': 450.25}, ...]
    '''
    signals = []
    # Strategy logic here
    return signals
    """, styles['Code']))
    content.append(Spacer(1, 12))
    
    # Installation and Setup
    content.append(Paragraph("Installation and Setup", heading_style))
    content.append(Preformatted("""
# Clone the repository
git clone https://github.com/fvgm-spec/ria-backtesting-framework.git
cd ria-backtesting-framework

# Install dependencies
pip install pandas numpy matplotlib

# Run example
python example_usage.py
    """, styles['Code']))
    
    # Build PDF
    doc.build(content)
    print("✓ PDF documentation generated: RIA_Backtesting_Framework_Documentation.pdf")

if __name__ == "__main__":
    create_pdf_documentation()
