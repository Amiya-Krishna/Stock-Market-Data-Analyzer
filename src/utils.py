# Utility Functions Module

import os
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def setup_logging(log_file: str = None):
    """
    Setup logging configuration
    
    Args:
        log_file (str): Optional log file path
    """
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    if log_file:
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    else:
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[logging.StreamHandler()]
        )


def validate_ticker(ticker: str) -> bool:
    """
    Validate stock ticker symbol
    
    Args:
        ticker (str): Ticker symbol
    
    Returns:
        bool: True if valid, False otherwise
    """
    if not ticker or not isinstance(ticker, str):
        return False
    
    if len(ticker) > 5 or len(ticker) < 1:
        return False
    
    if not ticker.isalpha():
        return False
    
    return True


def validate_date_range(start_date: str, end_date: str) -> bool:
    """
    Validate date range
    
    Args:
        start_date (str): Start date in format YYYY-MM-DD
        end_date (str): End date in format YYYY-MM-DD
    
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        if start >= end:
            logger.error("Start date must be before end date")
            return False
        
        if end > datetime.now():
            logger.error("End date cannot be in the future")
            return False
        
        return True
    
    except ValueError as e:
        logger.error(f"Invalid date format: {e}")
        return False


def format_currency(value: float, decimals: int = 2) -> str:
    """
    Format value as currency
    
    Args:
        value (float): Value to format
        decimals (int): Number of decimal places
    
    Returns:
        str: Formatted currency string
    """
    return f"${value:,.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format value as percentage
    
    Args:
        value (float): Value to format (0.05 for 5%)
        decimals (int): Number of decimal places
    
    Returns:
        str: Formatted percentage string
    """
    return f"{value*100:.{decimals}f}%"


def get_date_range(days: int = 365) -> tuple:
    """
    Get date range for data fetching
    
    Args:
        days (int): Number of days back from today
    
    Returns:
        tuple: (start_date, end_date) in YYYY-MM-DD format
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    return str(start_date), str(end_date)


def ensure_dir_exists(directory: str):
    """
    Ensure directory exists, create if not
    
    Args:
        directory (str): Directory path
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
        logger.info(f"Created directory: {directory}")


def get_file_size(filepath: str) -> str:
    """
    Get file size in human-readable format
    
    Args:
        filepath (str): Path to file
    
    Returns:
        str: Human-readable file size
    """
    if not os.path.exists(filepath):
        return "0 B"
    
    size = os.path.getsize(filepath)
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    
    return f"{size:.2f} TB"


def print_section(title: str, width: int = 80):
    """
    Print a formatted section header
    
    Args:
        title (str): Section title
        width (int): Width of the section
    """
    print("\n" + "="*width)
    print(title.center(width))
    print("="*width)


def print_key_value(key: str, value, indent: int = 0):
    """
    Print key-value pair with formatting
    
    Args:
        key (str): Key name
        value: Value
        indent (int): Indentation spaces
    """
    indent_str = " " * indent
    print(f"{indent_str}{key}: {value}")
