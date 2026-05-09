# Stock Market Data Analyzer Package

__version__ = "1.0.0"
__author__ = "Data Analyst"
__description__ = "A Python-based system for analyzing stock market data"

from src.ingest import fetch_stock_data, load_csv_data, save_to_csv, get_stock_info
from src.data_cleaner import clean_stock_data, validate_data, check_data_quality
from src.indicators import calculate_all_indicators, identify_signals, get_signal_summary
from src.analysis import (
    calculate_daily_returns,
    calculate_volatility,
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    generate_analysis_report
)
from src.visualization import create_all_visualizations
from src.report_generator import generate_text_report, generate_json_report, generate_csv_report, generate_pdf_report, print_summary
from src.utils import setup_logging, validate_ticker, validate_date_range

__all__ = [
    'fetch_stock_data',
    'load_csv_data',
    'save_to_csv',
    'get_stock_info',
    'clean_stock_data',
    'validate_data',
    'check_data_quality',
    'calculate_all_indicators',
    'identify_signals',
    'get_signal_summary',
    'calculate_daily_returns',
    'calculate_volatility',
    'calculate_sharpe_ratio',
    'calculate_max_drawdown',
    'generate_analysis_report',
    'create_all_visualizations',
    'generate_text_report',
    'generate_json_report',
    'generate_csv_report',
    'generate_pdf_report',
    'print_summary',
    'setup_logging',
    'validate_ticker',
    'validate_date_range',
]
