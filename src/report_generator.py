# Report Generation Module
# Generate comprehensive analysis reports

import pandas as pd
import json
import logging
import os
import textwrap
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from src.config import PDF_DIR, REPORTS_DIR, REPORT_DATE_FORMAT

logger = logging.getLogger(__name__)


def _to_serializable(value):
    """
    Convert pandas/numpy values into JSON-serializable Python values.
    """
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    if isinstance(value, pd.Timestamp):
        return value.isoformat()

    if isinstance(value, dict):
        return {k: _to_serializable(v) for k, v in value.items()}

    if isinstance(value, (list, tuple)):
        return [_to_serializable(v) for v in value]

    return value


def build_text_report_content(analysis_report: dict, ticker: str) -> str:
    """
    Build the report body once so it can be reused for TXT and PDF exports.
    """
    price_range = analysis_report['price_stats']['highest_price'] - analysis_report['price_stats']['lowest_price']
    current_range_position = (
        ((analysis_report['price_stats']['current_price'] - analysis_report['price_stats']['lowest_price']) / price_range * 100)
        if price_range
        else 0
    )

    return f"""
{'='*80}
STOCK MARKET DATA ANALYSIS REPORT
{'='*80}

Stock Ticker: {ticker}
Analysis Date: {analysis_report['analysis_date']}
Data Period: {analysis_report['data_period']}
Total Data Points: {analysis_report['data_points']}

{'='*80}
1. PRICE STATISTICS
{'='*80}
Current Price:        ${analysis_report['price_stats']['current_price']:.2f}
Highest Price:        ${analysis_report['price_stats']['highest_price']:.2f}
Lowest Price:         ${analysis_report['price_stats']['lowest_price']:.2f}
Average Price:        ${analysis_report['price_stats']['average_price']:.2f}
Median Price:         ${analysis_report['price_stats']['median_price']:.2f}
Std Dev (Price):      ${analysis_report['price_stats']['std_dev_price']:.2f}
Price Range:          ${analysis_report['price_stats']['price_range']:.2f}
52-Week High:         ${analysis_report['price_stats']['52_week_high']:.2f}
52-Week Low:          ${analysis_report['price_stats']['52_week_low']:.2f}

{'='*80}
2. VOLUME STATISTICS
{'='*80}
Average Volume:       {analysis_report['volume_stats']['average_volume']:,.0f}
Current Volume:       {analysis_report['volume_stats']['current_volume']:,.0f}
Highest Volume:       {analysis_report['volume_stats']['highest_volume']:,.0f}
Lowest Volume:        {analysis_report['volume_stats']['lowest_volume']:,.0f}
Volume Trend:         {analysis_report['volume_stats']['volume_trend']}

{'='*80}
3. RETURNS ANALYSIS
{'='*80}
Total Return:         {analysis_report['returns_analysis']['total_return']*100:.2f}%
Average Daily Return: {analysis_report['returns_analysis']['average_daily_return']*100:.4f}%
Annualized Volatility: {analysis_report['returns_analysis']['volatility']*100:.2f}%
Sharpe Ratio:         {analysis_report['returns_analysis']['sharpe_ratio']:.4f}
Maximum Drawdown:     {analysis_report['returns_analysis']['max_drawdown']*100:.2f}%

Positive Days:        {analysis_report['returns_analysis']['positive_days']} days
Negative Days:        {analysis_report['returns_analysis']['negative_days']} days
Win Rate:             {analysis_report['returns_analysis']['win_rate']*100:.2f}%

Average Positive Return: {analysis_report['returns_analysis']['avg_positive_return']*100:.4f}%
Average Negative Return: {analysis_report['returns_analysis']['avg_negative_return']*100:.4f}%

Best Day:             {analysis_report['returns_analysis']['best_day']*100:.4f}%
Worst Day:            {analysis_report['returns_analysis']['worst_day']*100:.4f}%

{'='*80}
4. TREND ANALYSIS
{'='*80}
Current Trend:        {analysis_report['trend']}

Support Level:        ${analysis_report['support_resistance']['support']:.2f}
Resistance Level:     ${analysis_report['support_resistance']['resistance']:.2f}
Pivot Point:          ${analysis_report['support_resistance']['pivot']:.2f}

{'='*80}
5. INTERPRETATION & INSIGHTS
{'='*80}

Price Movement:
- The stock is currently trading at ${analysis_report['price_stats']['current_price']:.2f}
- The price has ranged from ${analysis_report['price_stats']['lowest_price']:.2f} to ${analysis_report['price_stats']['highest_price']:.2f}
- The current price is {current_range_position:.1f}% of the range

Volatility:
- Annual volatility is {analysis_report['returns_analysis']['volatility']*100:.2f}%, indicating {('High' if analysis_report['returns_analysis']['volatility'] > 0.25 else 'Moderate' if analysis_report['returns_analysis']['volatility'] > 0.15 else 'Low')} price fluctuations
- Maximum drawdown of {analysis_report['returns_analysis']['max_drawdown']*100:.2f}% shows the largest peak-to-trough decline

Performance:
- Win rate of {analysis_report['returns_analysis']['win_rate']*100:.2f}% means {int(analysis_report['returns_analysis']['positive_days'])} days had positive returns out of {analysis_report['data_points']} trading days
- Sharpe ratio of {analysis_report['returns_analysis']['sharpe_ratio']:.4f} indicates {'Good' if analysis_report['returns_analysis']['sharpe_ratio'] > 1 else 'Fair' if analysis_report['returns_analysis']['sharpe_ratio'] > 0.5 else 'Poor'} risk-adjusted returns

Trend:
- Current trend is {analysis_report['trend']}
- Support is around ${analysis_report['support_resistance']['support']:.2f}
- Resistance is around ${analysis_report['support_resistance']['resistance']:.2f}

{'='*80}
DISCLAIMER
{'='*80}
This analysis is for educational purposes only and is NOT financial advice.
Past performance does not guarantee future results.
Always consult with a financial advisor before making investment decisions.

Report Generated: {datetime.now().strftime(REPORT_DATE_FORMAT)}
{'='*80}
"""


def generate_text_report(analysis_report: dict, ticker: str, output_dir: str = REPORTS_DIR) -> str:
    """
    Generate a text-based analysis report
    
    Args:
        analysis_report (dict): Analysis report dictionary
        ticker (str): Stock ticker symbol
        output_dir (str): Output directory
    
    Returns:
        str: Path to saved report
    """
    report_content = build_text_report_content(analysis_report, ticker)
    
    # Save report
    filepath = os.path.join(output_dir, f'{ticker}_analysis_report.txt')
    with open(filepath, 'w') as f:
        f.write(report_content)
    
    logger.info(f"Text report saved to {filepath}")
    return filepath


def generate_pdf_report(
    analysis_report: dict,
    ticker: str,
    chart_paths: dict | None = None,
    output_dir: str = PDF_DIR,
) -> str:
    """
    Generate a PDF report with summary text and optional chart pages.
    """
    filepath = os.path.join(output_dir, f'{ticker}_analysis_report.pdf')
    report_content = build_text_report_content(analysis_report, ticker).strip()

    with PdfPages(filepath) as pdf:
        wrapped_lines = []
        for line in report_content.splitlines():
            if not line.strip():
                wrapped_lines.append("")
                continue
            wrapped_lines.extend(textwrap.wrap(line, width=95) or [""])

        lines_per_page = 44
        for start in range(0, len(wrapped_lines), lines_per_page):
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.patch.set_facecolor("white")
            page_lines = wrapped_lines[start:start + lines_per_page]
            fig.text(
                0.06,
                0.97,
                "\n".join(page_lines),
                va="top",
                ha="left",
                family="monospace",
                fontsize=9,
            )
            pdf.savefig(fig, bbox_inches='tight')
            plt.close(fig)

        for chart_name, chart_path in (chart_paths or {}).items():
            if not chart_path or not os.path.exists(chart_path):
                continue
            fig = plt.figure(figsize=(11.69, 8.27))
            ax = fig.add_subplot(111)
            ax.imshow(plt.imread(chart_path))
            ax.axis("off")
            ax.set_title(chart_name.replace("_", " ").title(), fontsize=14, pad=12)
            pdf.savefig(fig, bbox_inches='tight')
            plt.close(fig)

    logger.info(f"PDF report saved to {filepath}")
    return filepath


def generate_json_report(analysis_report: dict, ticker: str, output_dir: str = REPORTS_DIR) -> str:
    """
    Generate a JSON-based analysis report
    
    Args:
        analysis_report (dict): Analysis report dictionary
        ticker (str): Stock ticker symbol
        output_dir (str): Output directory
    
    Returns:
        str: Path to saved report
    """
    report_data = {
        'ticker': ticker,
        'analysis_date': analysis_report['analysis_date'],
        'data_period': analysis_report['data_period'],
        'data_points': analysis_report['data_points'],
        'price_statistics': _to_serializable(analysis_report['price_stats']),
        'volume_statistics': _to_serializable(analysis_report['volume_stats']),
        'returns_analysis': _to_serializable(analysis_report['returns_analysis']),
        'trend': analysis_report['trend'],
        'support_resistance': _to_serializable(analysis_report['support_resistance']),
    }
    
    filepath = os.path.join(output_dir, f'{ticker}_analysis_report.json')
    with open(filepath, 'w') as f:
        json.dump(report_data, f, indent=2)
    
    logger.info(f"JSON report saved to {filepath}")
    return filepath


def generate_csv_report(df: pd.DataFrame, ticker: str, output_dir: str = REPORTS_DIR) -> str:
    """
    Generate a CSV report with all calculated data
    
    Args:
        df (pd.DataFrame): DataFrame with all data and indicators
        ticker (str): Stock ticker symbol
        output_dir (str): Output directory
    
    Returns:
        str: Path to saved CSV
    """
    # Select relevant columns
    cols_to_save = ['Date', 'Close', 'SMA_20', 'SMA_50', 'RSI_14', 'MACD', 
                    'BB_Upper', 'BB_Middle', 'BB_Lower', 'Volume']
    
    available_cols = [col for col in cols_to_save if col in df.columns]
    
    df_export = df[available_cols].copy()
    
    filepath = os.path.join(output_dir, f'{ticker}_data_with_indicators.csv')
    df_export.to_csv(filepath, index=False)
    
    logger.info(f"CSV report saved to {filepath}")
    return filepath


def generate_summary_table(analysis_report: dict) -> pd.DataFrame:
    """
    Generate a summary table of key metrics
    
    Args:
        analysis_report (dict): Analysis report dictionary
    
    Returns:
        pd.DataFrame: Summary table
    """
    summary_data = {
        'Metric': [
            'Current Price',
            'Highest Price',
            'Lowest Price',
            'Average Price',
            'Total Return',
            'Volatility (Annual)',
            'Sharpe Ratio',
            'Max Drawdown',
            'Win Rate',
            'Trend'
        ],
        'Value': [
            f"${analysis_report['price_stats']['current_price']:.2f}",
            f"${analysis_report['price_stats']['highest_price']:.2f}",
            f"${analysis_report['price_stats']['lowest_price']:.2f}",
            f"${analysis_report['price_stats']['average_price']:.2f}",
            f"{analysis_report['returns_analysis']['total_return']*100:.2f}%",
            f"{analysis_report['returns_analysis']['volatility']*100:.2f}%",
            f"{analysis_report['returns_analysis']['sharpe_ratio']:.4f}",
            f"{analysis_report['returns_analysis']['max_drawdown']*100:.2f}%",
            f"{analysis_report['returns_analysis']['win_rate']*100:.2f}%",
            analysis_report['trend']
        ]
    }
    
    return pd.DataFrame(summary_data)


def print_summary(analysis_report: dict, ticker: str):
    """
    Print analysis summary to console
    
    Args:
        analysis_report (dict): Analysis report dictionary
        ticker (str): Stock ticker symbol
    """
    print("\n" + "="*80)
    print(f"STOCK MARKET ANALYSIS SUMMARY: {ticker}")
    print("="*80)
    
    summary_df = generate_summary_table(analysis_report)
    print(summary_df.to_string(index=False))
    
    print("\n" + "="*80)
    print("DISCLAIMER: This analysis is for educational purposes only.")
    print("It is NOT financial advice. Consult with a financial advisor.")
    print("="*80 + "\n")
