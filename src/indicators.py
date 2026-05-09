# Technical Indicators Module
# Calculate various technical indicators for stock analysis

import pandas as pd
import numpy as np
import logging
from src.config import (SMA_FAST, SMA_SLOW, EMA_PERIOD, RSI_PERIOD, 
                        MACD_FAST, MACD_SLOW, MACD_SIGNAL, BB_PERIOD, BB_STD_DEV)

logger = logging.getLogger(__name__)


def calculate_sma(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Calculate Simple Moving Average (SMA)
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
        period (int): Period for moving average
    
    Returns:
        pd.Series: SMA values
    """
    return df['Close'].rolling(window=period).mean()


def calculate_ema(df: pd.DataFrame, period: int = 12) -> pd.Series:
    """
    Calculate Exponential Moving Average (EMA)
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
        period (int): Period for moving average
    
    Returns:
        pd.Series: EMA values
    """
    return df['Close'].ewm(span=period, adjust=False).mean()


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI)
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
        period (int): Period for RSI calculation
    
    Returns:
        pd.Series: RSI values (0-100)
    """
    delta = df['Close'].diff()
    
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """
    Calculate MACD (Moving Average Convergence Divergence)
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
        fast (int): Fast EMA period
        slow (int): Slow EMA period
        signal (int): Signal line period
    
    Returns:
        pd.DataFrame: DataFrame with MACD, Signal, and Histogram
    """
    ema_fast = df['Close'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['Close'].ewm(span=slow, adjust=False).mean()
    
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    
    return pd.DataFrame({
        'MACD': macd_line,
        'Signal': signal_line,
        'Histogram': histogram
    })


def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20, std_dev: float = 2) -> pd.DataFrame:
    """
    Calculate Bollinger Bands
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
        period (int): Period for moving average
        std_dev (float): Number of standard deviations
    
    Returns:
        pd.DataFrame: DataFrame with Upper Band, Middle Band, Lower Band
    """
    sma = df['Close'].rolling(window=period).mean()
    std = df['Close'].rolling(window=period).std()
    
    upper_band = sma + (std * std_dev)
    lower_band = sma - (std * std_dev)
    
    return pd.DataFrame({
        'Upper_Band': upper_band,
        'Middle_Band': sma,
        'Lower_Band': lower_band
    })


def calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Calculate Average True Range (ATR)
    
    Args:
        df (pd.DataFrame): DataFrame with 'High', 'Low', 'Close' columns
        period (int): Period for ATR calculation
    
    Returns:
        pd.Series: ATR values
    """
    # Calculate True Range
    high_low = df['High'] - df['Low']
    high_close = abs(df['High'] - df['Close'].shift())
    low_close = abs(df['Low'] - df['Close'].shift())
    
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    
    # Calculate ATR
    atr = true_range.rolling(window=period).mean()
    
    return atr


def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate all technical indicators
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
    
    Returns:
        pd.DataFrame: DataFrame with all indicators
    """
    logger.info("Calculating technical indicators...")
    
    df = df.copy()
    
    # Moving Averages
    df['SMA_20'] = calculate_sma(df, SMA_FAST)
    df['SMA_50'] = calculate_sma(df, SMA_SLOW)
    df['EMA_12'] = calculate_ema(df, EMA_PERIOD)
    
    # RSI
    df['RSI_14'] = calculate_rsi(df, RSI_PERIOD)
    
    # MACD
    macd_df = calculate_macd(df, MACD_FAST, MACD_SLOW, MACD_SIGNAL)
    df['MACD'] = macd_df['MACD']
    df['MACD_Signal'] = macd_df['Signal']
    df['MACD_Histogram'] = macd_df['Histogram']
    
    # Bollinger Bands
    bb_df = calculate_bollinger_bands(df, BB_PERIOD, BB_STD_DEV)
    df['BB_Upper'] = bb_df['Upper_Band']
    df['BB_Middle'] = bb_df['Middle_Band']
    df['BB_Lower'] = bb_df['Lower_Band']
    
    # ATR
    df['ATR_14'] = calculate_atr(df, 14)
    
    logger.info("Technical indicators calculated successfully")
    
    return df


def identify_signals(df: pd.DataFrame) -> pd.DataFrame:
    """
    Identify trading signals based on indicators
    
    Args:
        df (pd.DataFrame): DataFrame with indicators
    
    Returns:
        pd.DataFrame: DataFrame with signals
    """
    df = df.copy()
    
    # SMA Cross Signal
    df['SMA_Signal'] = 'HOLD'
    df.loc[df['SMA_20'] > df['SMA_50'], 'SMA_Signal'] = 'BUY'
    df.loc[df['SMA_20'] < df['SMA_50'], 'SMA_Signal'] = 'SELL'
    
    # RSI Signal
    df['RSI_Signal'] = 'NEUTRAL'
    df.loc[df['RSI_14'] < 30, 'RSI_Signal'] = 'OVERSOLD'
    df.loc[df['RSI_14'] > 70, 'RSI_Signal'] = 'OVERBOUGHT'
    df.loc[(df['RSI_14'] >= 30) & (df['RSI_14'] <= 70), 'RSI_Signal'] = 'NEUTRAL'
    
    # Bollinger Bands Signal
    df['BB_Signal'] = 'MIDDLE'
    df.loc[df['Close'] > df['BB_Upper'], 'BB_Signal'] = 'ABOVE_UPPER'
    df.loc[df['Close'] < df['BB_Lower'], 'BB_Signal'] = 'BELOW_LOWER'
    
    logger.info("Trading signals identified")
    
    return df


def get_signal_summary(df: pd.DataFrame) -> dict:
    """
    Get summary of current signals
    
    Args:
        df (pd.DataFrame): DataFrame with signals
    
    Returns:
        dict: Signal summary
    """
    latest = df.iloc[-1]
    
    return {
        'date': latest['Date'],
        'price': latest['Close'],
        'sma_signal': latest['SMA_Signal'],
        'rsi_signal': latest['RSI_Signal'],
        'bb_signal': latest['BB_Signal'],
        'rsi_value': round(latest['RSI_14'], 2),
        'sma_20': round(latest['SMA_20'], 2),
        'sma_50': round(latest['SMA_50'], 2),
    }
