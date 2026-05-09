# Configuration settings for Stock Market Data Analyzer
import os
from datetime import datetime, timedelta

# Project Paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
OUTPUT_DIR = os.path.join(PROJECT_ROOT, 'outputs')
REPORTS_DIR = os.path.join(OUTPUT_DIR, 'reports')
IMAGES_DIR = os.path.join(OUTPUT_DIR, 'charts')
PDF_DIR = os.path.join(OUTPUT_DIR, 'pdfs')
UPLOADS_DIR = os.path.join(OUTPUT_DIR, 'uploads')
DB_DIR = os.path.join(PROJECT_ROOT, 'db')
YFINANCE_CACHE_DIR = os.path.join(OUTPUT_DIR, 'yfinance-cache')

# Create directories if they don't exist
for directory in [DATA_DIR, OUTPUT_DIR, REPORTS_DIR, IMAGES_DIR, PDF_DIR, UPLOADS_DIR, DB_DIR, YFINANCE_CACHE_DIR]:
    os.makedirs(directory, exist_ok=True)

# Database Configuration
DB_PATH = os.path.join(DB_DIR, 'market_data.db')

# Data Fetching Configuration
DEFAULT_TICKER = 'AAPL'
DEFAULT_START_DATE = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
DEFAULT_END_DATE = datetime.now().strftime('%Y-%m-%d')

# Technical Indicators Configuration
SMA_FAST = 20      # Fast moving average period
SMA_SLOW = 50      # Slow moving average period
EMA_PERIOD = 12    # Exponential moving average period
RSI_PERIOD = 14    # RSI period
MACD_FAST = 12     # MACD fast period
MACD_SLOW = 26     # MACD slow period
MACD_SIGNAL = 9    # MACD signal period
BB_PERIOD = 20     # Bollinger Bands period
BB_STD_DEV = 2     # Bollinger Bands standard deviations

# Analysis Configuration
MIN_DATA_POINTS = 50  # Minimum data points required for analysis

# Visualization Configuration
CHART_WIDTH = 14
CHART_HEIGHT = 6
CHART_DPI = 100
CHART_STYLE = 'seaborn-v0_8-darkgrid'

# Report Configuration
REPORT_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
