# Data Ingestion Module
# Fetches stock market data from Yahoo Finance
import logging
import os
from typing import Optional

import pandas as pd
import yfinance as yf

from src.config import DATA_DIR, YFINANCE_CACHE_DIR

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def configure_yfinance_cache(cache_dir: str = YFINANCE_CACHE_DIR) -> str:
    """
    Configure yfinance to use a workspace-local writable cache directory.
    """
    os.makedirs(cache_dir, exist_ok=True)

    try:
        import yfinance.cache as yf_cache

        yf_cache.set_tz_cache_location(cache_dir)
        if hasattr(yf_cache, "_CookieDBManager"):
            yf_cache._CookieDBManager.set_location(cache_dir)
    except Exception as exc:
        logger.warning(f"Unable to configure yfinance cache directory: {exc}")

    return cache_dir


def _normalize_downloaded_data(data: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize yfinance output across versions and download modes.
    """
    if data is None or data.empty:
        return data

    normalized = data.copy()

    if isinstance(normalized.columns, pd.MultiIndex):
        normalized.columns = normalized.columns.get_level_values(0)

    normalized = normalized.reset_index()

    rename_map = {
        "Adj Close": "Adj Close",
        "AdjClose": "Adj Close",
        "Datetime": "Date",
        "index": "Date",
    }
    normalized = normalized.rename(columns=rename_map)

    expected_columns = ["Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]
    available_columns = [col for col in expected_columns if col in normalized.columns]
    normalized = normalized[available_columns].copy()

    if "Adj Close" not in normalized.columns and "Close" in normalized.columns:
        normalized["Adj Close"] = normalized["Close"]

    normalized["Date"] = pd.to_datetime(normalized["Date"])
    normalized = normalized.sort_values("Date").reset_index(drop=True)

    numeric_columns = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    for column in numeric_columns:
        if column in normalized.columns:
            normalized[column] = pd.to_numeric(normalized[column], errors="coerce")

    return normalized


def fetch_stock_data(ticker: str, 
                     start_date: str, 
                     end_date: str) -> Optional[pd.DataFrame]:
    """
    Fetch historical stock data from Yahoo Finance
    
    Args:
        ticker (str): Stock ticker symbol (e.g., 'AAPL')
        start_date (str): Start date in format 'YYYY-MM-DD'
        end_date (str): End date in format 'YYYY-MM-DD'
    
    Returns:
        pd.DataFrame: DataFrame with columns [Date, Open, High, Low, Close, Adj Close, Volume]
    
    Example:
        >>> df = fetch_stock_data('AAPL', '2023-01-01', '2024-01-01')
    """
    try:
        logger.info(f"Fetching data for {ticker} from {start_date} to {end_date}...")

        configure_yfinance_cache()

        # Download data from Yahoo Finance
        data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False, progress=False)

        if data.empty:
            logger.error(f"No data found for ticker {ticker}")
            return None

        data = _normalize_downloaded_data(data)

        required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            logger.error(f"Downloaded data is missing required columns: {missing_columns}")
            return None
        
        logger.info(f"Successfully fetched {len(data)} records for {ticker}")
        return data
    
    except Exception as e:
        logger.error(f"Error fetching data for {ticker}: {str(e)}")
        return None


def load_csv_data(file_path: str) -> Optional[pd.DataFrame]:
    """
    Load stock data from CSV file
    
    Args:
        file_path (str): Path to CSV file
    
    Returns:
        pd.DataFrame: DataFrame with stock data
    """
    try:
        logger.info(f"Loading data from CSV: {file_path}...")
        
        data = pd.read_csv(file_path)

        data.rename(columns={
            'date': 'Date',
            'datetime': 'Date',
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'adj_close': 'Adj Close',
            'adj close': 'Adj Close',
            'volume': 'Volume'
        }, inplace=True)

        if 'Adj Close' not in data.columns and 'Close' in data.columns:
            data['Adj Close'] = data['Close']
        
        # Convert Date to datetime
        data['Date'] = pd.to_datetime(data['Date'])
        
        numeric_columns = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
        for column in numeric_columns:
            if column in data.columns:
                data[column] = pd.to_numeric(data[column], errors='coerce')

        data = data.sort_values('Date').reset_index(drop=True)
        
        logger.info(f"Successfully loaded {len(data)} records from CSV")
        return data
    
    except Exception as e:
        logger.error(f"Error loading CSV file: {str(e)}")
        return None


def save_to_csv(df: pd.DataFrame, ticker: str, output_dir: str = DATA_DIR) -> str:
    """
    Save stock data to CSV file
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
        ticker (str): Stock ticker symbol
        output_dir (str): Output directory path
    
    Returns:
        str: Path to saved CSV file
    """
    try:
        file_path = f"{output_dir}/{ticker}_data.csv"
        df.to_csv(file_path, index=False)
        logger.info(f"Data saved to {file_path}")
        return file_path
    
    except Exception as e:
        logger.error(f"Error saving CSV file: {str(e)}")
        return None


def get_stock_info(ticker: str) -> dict:
    """
    Get basic stock information
    
    Args:
        ticker (str): Stock ticker symbol
    
    Returns:
        dict: Dictionary with stock information
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        return {
            'ticker': ticker,
            'name': info.get('longName', 'N/A'),
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A'),
            'currency': info.get('currency', 'USD'),
            'current_price': info.get('currentPrice', 'N/A'),
            '52_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
            '52_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
        }
    except Exception as e:
        logger.error(f"Error fetching stock info for {ticker}: {str(e)}")
        return {}
