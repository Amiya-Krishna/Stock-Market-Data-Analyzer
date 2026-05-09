# Analysis Module
# Calculate financial metrics, returns, volatility, and performance analysis

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def calculate_daily_returns(df: pd.DataFrame) -> pd.Series:
    """
    Calculate daily percentage returns
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
    
    Returns:
        pd.Series: Daily returns (in decimal format, e.g., 0.05 for 5%)
    """
    returns = df['Close'].pct_change()
    logger.info(f"Calculated daily returns for {len(returns)} days")
    return returns


def calculate_cumulative_returns(df: pd.DataFrame) -> pd.Series:
    """
    Calculate cumulative returns over time
    
    Args:
        df (pd.DataFrame): DataFrame with daily returns
    
    Returns:
        pd.Series: Cumulative returns
    """
    cumulative = (1 + df).cumprod() - 1
    return cumulative


def calculate_volatility(returns: pd.Series, periods: int = 252) -> float:
    """
    Calculate annualized volatility
    
    Args:
        returns (pd.Series): Daily returns
        periods (int): Trading periods per year (default 252)
    
    Returns:
        float: Annualized volatility
    """
    daily_volatility = returns.std()
    annualized_volatility = daily_volatility * np.sqrt(periods)
    logger.info(f"Annualized volatility: {annualized_volatility:.4f}")
    return annualized_volatility


def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02, periods: int = 252) -> float:
    """
    Calculate Sharpe Ratio
    
    Args:
        returns (pd.Series): Daily returns
        risk_free_rate (float): Annual risk-free rate (default 2%)
        periods (int): Trading periods per year
    
    Returns:
        float: Sharpe Ratio
    """
    excess_returns = returns - (risk_free_rate / periods)
    sharpe = excess_returns.mean() / excess_returns.std() * np.sqrt(periods)
    logger.info(f"Sharpe Ratio: {sharpe:.4f}")
    return sharpe


def calculate_max_drawdown(prices: pd.Series) -> float:
    """
    Calculate maximum drawdown
    
    Args:
        prices (pd.Series): Price series
    
    Returns:
        float: Maximum drawdown (negative value)
    """
    cumulative_returns = (1 + prices.pct_change()).cumprod()
    running_max = cumulative_returns.expanding().max()
    drawdown = (cumulative_returns - running_max) / running_max
    max_dd = drawdown.min()
    logger.info(f"Maximum Drawdown: {max_dd:.4f}")
    return max_dd


def calculate_price_statistics(df: pd.DataFrame) -> dict:
    """
    Calculate price statistics
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close', 'High', 'Low' columns
    
    Returns:
        dict: Price statistics
    """
    close_prices = df['Close']
    
    stats = {
        'current_price': close_prices.iloc[-1],
        'highest_price': df['High'].max(),
        'lowest_price': df['Low'].min(),
        'average_price': close_prices.mean(),
        'median_price': close_prices.median(),
        'std_dev_price': close_prices.std(),
        'price_range': df['High'].max() - df['Low'].min(),
        '52_week_high': close_prices.max() if len(df) >= 252 else close_prices.max(),
        '52_week_low': close_prices.min() if len(df) >= 252 else close_prices.min(),
    }
    
    logger.info("Price statistics calculated")
    return stats


def calculate_volume_statistics(df: pd.DataFrame) -> dict:
    """
    Calculate volume statistics
    
    Args:
        df (pd.DataFrame): DataFrame with 'Volume' column
    
    Returns:
        dict: Volume statistics
    """
    volume = df['Volume']
    
    stats = {
        'average_volume': volume.mean(),
        'current_volume': volume.iloc[-1],
        'highest_volume': volume.max(),
        'lowest_volume': volume.min(),
        'volume_trend': 'Increasing' if volume.iloc[-1] > volume.mean() else 'Decreasing',
    }
    
    logger.info("Volume statistics calculated")
    return stats


def calculate_returns_analysis(df: pd.DataFrame) -> dict:
    """
    Calculate comprehensive returns analysis
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
    
    Returns:
        dict: Returns analysis metrics
    """
    returns = calculate_daily_returns(df)
    cumulative_ret = calculate_cumulative_returns(returns)
    
    analysis = {
        'total_return': cumulative_ret.iloc[-1],
        'average_daily_return': returns.mean(),
        'volatility': calculate_volatility(returns),
        'sharpe_ratio': calculate_sharpe_ratio(returns),
        'max_drawdown': calculate_max_drawdown(df['Close']),
        'positive_days': (returns > 0).sum(),
        'negative_days': (returns < 0).sum(),
        'win_rate': (returns > 0).sum() / len(returns) if len(returns) > 0 else 0,
        'avg_positive_return': returns[returns > 0].mean(),
        'avg_negative_return': returns[returns < 0].mean(),
        'best_day': returns.max(),
        'worst_day': returns.min(),
    }
    
    logger.info("Returns analysis completed")
    return analysis


def calculate_trend(df: pd.DataFrame) -> str:
    """
    Determine price trend
    
    Args:
        df (pd.DataFrame): DataFrame with 'Close' column
    
    Returns:
        str: Trend ('Uptrend', 'Downtrend', 'Sideways')
    """
    sma_20 = df['Close'].rolling(window=20).mean()
    sma_50 = df['Close'].rolling(window=50).mean()
    
    latest_price = df['Close'].iloc[-1]
    latest_sma20 = sma_20.iloc[-1]
    latest_sma50 = sma_50.iloc[-1]
    
    if latest_price > latest_sma20 > latest_sma50:
        trend = 'Strong Uptrend'
    elif latest_price > latest_sma20:
        trend = 'Uptrend'
    elif latest_price < latest_sma20 < latest_sma50:
        trend = 'Strong Downtrend'
    elif latest_price < latest_sma20:
        trend = 'Downtrend'
    else:
        trend = 'Sideways'
    
    logger.info(f"Current trend: {trend}")
    return trend


def calculate_support_resistance(df: pd.DataFrame, lookback: int = 20) -> dict:
    """
    Calculate support and resistance levels
    
    Args:
        df (pd.DataFrame): DataFrame with 'High', 'Low' columns
        lookback (int): Number of periods to look back
    
    Returns:
        dict: Support and resistance levels
    """
    recent_data = df.tail(lookback)
    
    resistance = recent_data['High'].max()
    support = recent_data['Low'].min()
    pivot = (resistance + support) / 2
    
    return {
        'resistance': resistance,
        'support': support,
        'pivot': pivot,
    }


def generate_analysis_report(df: pd.DataFrame, ticker: str) -> dict:
    """
    Generate comprehensive analysis report
    
    Args:
        df (pd.DataFrame): DataFrame with all data and indicators
        ticker (str): Stock ticker symbol
    
    Returns:
        dict: Complete analysis report
    """
    logger.info(f"Generating analysis report for {ticker}...")
    
    report = {
        'ticker': ticker,
        'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'data_period': f"{df['Date'].min().date()} to {df['Date'].max().date()}",
        'data_points': len(df),
        'price_stats': calculate_price_statistics(df),
        'volume_stats': calculate_volume_statistics(df),
        'returns_analysis': calculate_returns_analysis(df),
        'trend': calculate_trend(df),
        'support_resistance': calculate_support_resistance(df),
    }
    
    logger.info("Analysis report generated successfully")
    return report
