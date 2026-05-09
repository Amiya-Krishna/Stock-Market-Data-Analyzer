# Visualization Module
# Create charts and visualizations for stock data analysis

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os
from src.config import IMAGES_DIR, CHART_WIDTH, CHART_HEIGHT, CHART_DPI, CHART_STYLE

logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.style.use(CHART_STYLE)


def create_price_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create stock price chart
    
    Args:
        df (pd.DataFrame): DataFrame with stock data
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_HEIGHT), dpi=CHART_DPI)
    
    ax.plot(df['Date'], df['Close'], linewidth=2, label='Close Price', color='#1f77b4')
    ax.fill_between(df['Date'], df['Low'], df['High'], alpha=0.2, color='#1f77b4')
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Price (USD)', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - Stock Price Chart', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_price_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"Price chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_moving_average_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create moving average chart
    
    Args:
        df (pd.DataFrame): DataFrame with SMA_20 and SMA_50
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_HEIGHT), dpi=CHART_DPI)
    
    ax.plot(df['Date'], df['Close'], linewidth=2, label='Close Price', color='#1f77b4', alpha=0.7)
    ax.plot(df['Date'], df['SMA_20'], linewidth=2, label='SMA 20', color='#ff7f0e')
    ax.plot(df['Date'], df['SMA_50'], linewidth=2, label='SMA 50', color='#2ca02c')
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Price (USD)', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - Moving Averages Chart', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_moving_average_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"Moving average chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_rsi_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create RSI indicator chart
    
    Args:
        df (pd.DataFrame): DataFrame with RSI_14
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5), dpi=CHART_DPI)
    
    ax.plot(df['Date'], df['RSI_14'], linewidth=2, label='RSI (14)', color='#d62728')
    ax.axhline(y=70, color='r', linestyle='--', linewidth=1, label='Overbought (70)', alpha=0.7)
    ax.axhline(y=30, color='g', linestyle='--', linewidth=1, label='Oversold (30)', alpha=0.7)
    ax.fill_between(df['Date'], 30, 70, alpha=0.1, color='gray')
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('RSI', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - RSI (14) Chart', fontsize=14, fontweight='bold', pad=20)
    ax.set_ylim([0, 100])
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_rsi_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"RSI chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_macd_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create MACD indicator chart
    
    Args:
        df (pd.DataFrame): DataFrame with MACD columns
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5), dpi=CHART_DPI)
    
    ax.plot(df['Date'], df['MACD'], linewidth=2, label='MACD', color='#1f77b4')
    ax.plot(df['Date'], df['MACD_Signal'], linewidth=2, label='Signal', color='#ff7f0e')
    ax.bar(df['Date'], df['MACD_Histogram'], label='Histogram', color='#2ca02c', alpha=0.3)
    
    ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('MACD', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - MACD Chart', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_macd_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"MACD chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_bollinger_bands_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create Bollinger Bands chart
    
    Args:
        df (pd.DataFrame): DataFrame with Bollinger Bands columns
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_HEIGHT), dpi=CHART_DPI)
    
    ax.plot(df['Date'], df['Close'], linewidth=2, label='Close Price', color='#1f77b4')
    ax.plot(df['Date'], df['BB_Upper'], linewidth=1.5, label='Upper Band', color='#ff7f0e', linestyle='--')
    ax.plot(df['Date'], df['BB_Middle'], linewidth=1.5, label='Middle Band (SMA)', color='#2ca02c', linestyle='--')
    ax.plot(df['Date'], df['BB_Lower'], linewidth=1.5, label='Lower Band', color='#d62728', linestyle='--')
    ax.fill_between(df['Date'], df['BB_Upper'], df['BB_Lower'], alpha=0.1, color='gray')
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Price (USD)', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - Bollinger Bands Chart', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_bollinger_bands_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"Bollinger Bands chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_returns_distribution(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create daily returns distribution chart
    
    Args:
        df (pd.DataFrame): DataFrame with daily returns
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    returns = df['Close'].pct_change().dropna()
    
    fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5), dpi=CHART_DPI)
    
    ax.hist(returns, bins=50, color='#1f77b4', alpha=0.7, edgecolor='black')
    ax.axvline(returns.mean(), color='r', linestyle='--', linewidth=2, label=f'Mean: {returns.mean():.4f}')
    ax.axvline(returns.median(), color='g', linestyle='--', linewidth=2, label=f'Median: {returns.median():.4f}')
    
    ax.set_xlabel('Daily Returns', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title(f'{ticker} - Daily Returns Distribution', fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_returns_distribution.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"Returns distribution chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_volume_chart(df: pd.DataFrame, ticker: str, save: bool = True) -> str:
    """
    Create volume chart
    
    Args:
        df (pd.DataFrame): DataFrame with volume data
        ticker (str): Stock ticker symbol
        save (bool): Whether to save the chart
    
    Returns:
        str: Path to saved chart
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(CHART_WIDTH, CHART_HEIGHT), dpi=CHART_DPI, 
                                     gridspec_kw={'height_ratios': [3, 1]})
    
    # Price chart
    ax1.plot(df['Date'], df['Close'], linewidth=2, label='Close Price', color='#1f77b4')
    ax1.set_ylabel('Price (USD)', fontsize=12, fontweight='bold')
    ax1.set_title(f'{ticker} - Price and Volume Chart', fontsize=14, fontweight='bold', pad=20)
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # Volume chart
    colors = ['#2ca02c' if df['Close'].iloc[i] >= df['Close'].iloc[i-1] else '#d62728' 
              for i in range(1, len(df))]
    colors.insert(0, '#1f77b4')
    
    ax2.bar(df['Date'], df['Volume'], color=colors, alpha=0.7)
    ax2.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Volume', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save:
        filepath = os.path.join(IMAGES_DIR, f'{ticker}_volume_chart.png')
        plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
        logger.info(f"Volume chart saved to {filepath}")
        plt.close()
        return filepath
    
    return None


def create_all_visualizations(df: pd.DataFrame, ticker: str) -> dict:
    """
    Create all visualizations for the stock
    
    Args:
        df (pd.DataFrame): DataFrame with all data and indicators
        ticker (str): Stock ticker symbol
    
    Returns:
        dict: Paths to all created charts
    """
    logger.info(f"Creating all visualizations for {ticker}...")
    
    charts = {
        'price_chart': create_price_chart(df, ticker),
        'moving_average_chart': create_moving_average_chart(df, ticker),
        'rsi_chart': create_rsi_chart(df, ticker),
        'macd_chart': create_macd_chart(df, ticker),
        'bollinger_bands_chart': create_bollinger_bands_chart(df, ticker),
        'returns_distribution': create_returns_distribution(df, ticker),
        'volume_chart': create_volume_chart(df, ticker),
    }
    
    logger.info("All visualizations created successfully")
    return charts
