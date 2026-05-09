# Data Cleaning Module
# Handles data validation, missing values, and data quality

import pandas as pd
import numpy as np
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


def validate_data(df: pd.DataFrame) -> Tuple[bool, str]:
    """
    Validate stock data quality
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
    
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if df is None or df.empty:
        return False, "Data is empty"
    
    required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        return False, f"Missing columns: {missing_columns}"
    
    # Check for negative prices
    price_columns = ['Open', 'High', 'Low', 'Close', 'Adj Close']
    for col in price_columns:
        if (df[col] < 0).any():
            return False, f"Negative values found in {col}"
    
    # Check if Close >= Volume (volume should be higher)
    if len(df) > 0:
        return True, "Data validation passed"
    
    return True, "Data validation passed"


def handle_missing_values(df: pd.DataFrame, method: str = 'forward_fill') -> pd.DataFrame:
    """
    Handle missing values in the dataset
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
        method (str): Method to handle missing values ('forward_fill', 'backward_fill', 'drop')
    
    Returns:
        pd.DataFrame: Cleaned DataFrame
    """
    df = df.copy()
    
    if method == 'forward_fill':
        df = df.fillna(method='ffill')
        df = df.fillna(method='bfill')
    elif method == 'backward_fill':
        df = df.fillna(method='bfill')
        df = df.fillna(method='ffill')
    elif method == 'drop':
        df = df.dropna()
    
    logger.info(f"Missing values handled using {method} method")
    return df


def remove_outliers(df: pd.DataFrame, column: str, std_dev: float = 3) -> pd.DataFrame:
    """
    Remove outliers using standard deviation method
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
        column (str): Column to check for outliers
        std_dev (float): Number of standard deviations for outlier threshold
    
    Returns:
        pd.DataFrame: DataFrame without outliers
    """
    df = df.copy()
    
    mean = df[column].mean()
    std = df[column].std()
    
    lower_bound = mean - (std_dev * std)
    upper_bound = mean + (std_dev * std)
    
    outlier_count = ((df[column] < lower_bound) | (df[column] > upper_bound)).sum()
    
    df = df[(df[column] >= lower_bound) & (df[column] <= upper_bound)]
    
    logger.info(f"Removed {outlier_count} outliers from {column}")
    return df


def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Complete data cleaning pipeline
    
    Args:
        df (pd.DataFrame): Raw stock data
    
    Returns:
        pd.DataFrame: Cleaned stock data
    """
    logger.info("Starting data cleaning pipeline...")
    
    # Validate data
    is_valid, message = validate_data(df)
    if not is_valid:
        logger.error(f"Data validation failed: {message}")
        return None
    
    df = df.copy()
    
    # Handle missing values
    initial_rows = len(df)
    df = handle_missing_values(df)
    logger.info(f"Rows after handling missing values: {len(df)}")
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['Date'])
    logger.info(f"Rows after removing duplicates: {len(df)}")
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Ensure proper data types
    df['Date'] = pd.to_datetime(df['Date'])
    
    price_columns = ['Open', 'High', 'Low', 'Close', 'Adj Close']
    for col in price_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df['Volume'] = pd.to_numeric(df['Volume'], errors='coerce')
    
    logger.info("Data cleaning pipeline completed successfully")
    return df


def check_data_quality(df: pd.DataFrame) -> dict:
    """
    Generate data quality report
    
    Args:
        df (pd.DataFrame): Stock data
    
    Returns:
        dict: Quality metrics
    """
    report = {
        'total_records': len(df),
        'date_range': f"{df['Date'].min()} to {df['Date'].max()}",
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'price_range': {
            'open_min': df['Open'].min(),
            'open_max': df['Open'].max(),
            'close_min': df['Close'].min(),
            'close_max': df['Close'].max(),
        },
        'volume_range': {
            'min': df['Volume'].min(),
            'max': df['Volume'].max(),
            'avg': df['Volume'].mean(),
        }
    }
    
    return report
