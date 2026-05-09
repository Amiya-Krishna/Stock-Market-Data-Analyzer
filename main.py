"""
Stock Market Data Analyzer - Main Application
A comprehensive Python system for analyzing stock market data
"""

import sys
import os
from src.config import DEFAULT_TICKER, DEFAULT_START_DATE, DEFAULT_END_DATE
from src import (
    setup_logging,
    print_summary,
    validate_ticker,
    validate_date_range,
)
from src.utils import print_section, ensure_dir_exists
from src.config import DATA_DIR, OUTPUT_DIR, REPORTS_DIR, IMAGES_DIR
from src.pipeline import run_analysis_pipeline

# Setup logging
setup_logging()


def main():
    """
    Main application flow
    """
    print_section("STOCK MARKET DATA ANALYZER", 80)
    print("Welcome to the Stock Market Data Analyzer!")
    print("This tool analyzes historical stock data and generates insights.\n")
    
    # Get user input
    ticker = input(f"Enter stock ticker (default: {DEFAULT_TICKER}): ").strip().upper()
    if not ticker:
        ticker = DEFAULT_TICKER
    
    # Validate ticker
    if not validate_ticker(ticker):
        print(f"Error: Invalid ticker '{ticker}'")
        return
    
    start_date = input(f"Enter start date YYYY-MM-DD (default: {DEFAULT_START_DATE}): ").strip()
    if not start_date:
        start_date = DEFAULT_START_DATE
    
    end_date = input(f"Enter end date YYYY-MM-DD (default: {DEFAULT_END_DATE}): ").strip()
    if not end_date:
        end_date = DEFAULT_END_DATE
    
    # Validate date range
    if not validate_date_range(start_date, end_date):
        print("Error: Invalid date range")
        return
    
    print_section(f"Fetching Data for {ticker}", 80)
    print(f"Ticker: {ticker}")
    print(f"Date Range: {start_date} to {end_date}\n")
    
    # Ensure directories exist
    for directory in [DATA_DIR, OUTPUT_DIR, REPORTS_DIR, IMAGES_DIR]:
        ensure_dir_exists(directory)
    
    print("Running analysis pipeline...")
    try:
        result = run_analysis_pipeline(ticker, start_date, end_date, source="live")
    except Exception as exc:
        print(f"Error: {exc}")
        print("Tip: launch `python app.py` and use CSV or Demo mode if live download is unavailable.")
        return

    df = result["enriched_data"]
    analysis_report = result["analysis_report"]
    signal_summary = result["signal_summary"]
    charts = result["charts"]
    text_report_path = result["report_paths"]["text"]
    json_report_path = result["report_paths"]["json"]
    csv_report_path = result["report_paths"]["csv"]
    pdf_report_path = result["report_paths"]["pdf"]

    print(f"✓ Successfully analyzed {len(df)} records")
    print(f"  Data source: {result['data_origin']}")
    print(f"  Date range: {df['Date'].min().date()} to {df['Date'].max().date()}\n")
    
    # Display signal summary
    print_section("CURRENT SIGNALS", 80)
    print(f"Date: {signal_summary['date'].date()}")
    print(f"Price: ${signal_summary['price']:.2f}")
    print(f"SMA Signal: {signal_summary['sma_signal']}")
    print(f"RSI Signal: {signal_summary['rsi_signal']} (RSI: {signal_summary['rsi_value']})")
    print(f"BB Signal: {signal_summary['bb_signal']}")
    print(f"SMA 20: ${signal_summary['sma_20']:.2f}")
    print(f"SMA 50: ${signal_summary['sma_50']:.2f}\n")
    
    # List created charts
    print("Created charts:")
    for chart_name, chart_path in charts.items():
        if chart_path:
            print(f"  • {chart_name}: {os.path.basename(chart_path)}")
    print()
    
    # Display summary
    print_section("ANALYSIS SUMMARY", 80)
    print_summary(analysis_report, ticker)
    
    # Final summary
    print_section("OUTPUT FILES", 80)
    print(f"Data File: {result['data_path']}")
    print(f"\nReports:")
    print(f"  • Text Report: {text_report_path}")
    print(f"  • JSON Report: {json_report_path}")
    print(f"  • CSV Report: {csv_report_path}")
    print(f"  • PDF Report: {pdf_report_path}")
    print(f"\nCharts saved in: {IMAGES_DIR}")
    print(f"\nAll output files are ready for download!\n")
    
    print_section("ANALYSIS COMPLETE", 80)
    print(f"Thank you for using Stock Market Data Analyzer!\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)
