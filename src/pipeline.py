from typing import Dict, Optional

import numpy as np
import pandas as pd

from src.analysis import generate_analysis_report
from src.config import IMAGES_DIR, OUTPUT_DIR, PDF_DIR, REPORTS_DIR
from src.data_cleaner import check_data_quality, clean_stock_data
from src.indicators import calculate_all_indicators, get_signal_summary, identify_signals
from src.ingest import fetch_stock_data, load_csv_data, save_to_csv
from src.report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_pdf_report,
    generate_text_report,
)
from src.utils import ensure_dir_exists
from src.visualization import create_all_visualizations


def generate_demo_data(
    ticker: str,
    start_date: str,
    end_date: str,
) -> pd.DataFrame:
    """
    Create deterministic demo data so the UI works even without internet access.
    """
    dates = pd.date_range(start=start_date, end=end_date, freq="B")
    if len(dates) < 60:
        dates = pd.date_range(end=pd.Timestamp(end_date), periods=120, freq="B")

    base = np.linspace(120, 165, len(dates))
    seasonal = 6 * np.sin(np.linspace(0, 10, len(dates)))
    momentum = np.linspace(0, 8, len(dates))

    close = base + seasonal + momentum
    open_price = close + np.sin(np.linspace(0, 18, len(dates))) * 1.4
    high = np.maximum(open_price, close) + 1.8
    low = np.minimum(open_price, close) - 1.6
    volume = (1_200_000 + (np.cos(np.linspace(0, 14, len(dates))) + 1.5) * 180_000).astype(int)

    return pd.DataFrame(
        {
            "Date": dates,
            "Open": open_price,
            "High": high,
            "Low": low,
            "Close": close,
            "Adj Close": close,
            "Volume": volume,
        }
    )


def run_analysis_pipeline(
    ticker: str,
    start_date: str,
    end_date: str,
    source: str = "live",
    csv_path: Optional[str] = None,
) -> Dict:
    """
    Run the full stock analysis workflow and return structured results for CLI or UI use.
    """
    for directory in [OUTPUT_DIR, REPORTS_DIR, IMAGES_DIR, PDF_DIR]:
        ensure_dir_exists(directory)

    if source == "csv":
        if not csv_path:
            raise ValueError("A CSV path is required when source='csv'.")
        raw_df = load_csv_data(csv_path)
        data_origin = "CSV Upload"
    elif source == "demo":
        raw_df = generate_demo_data(ticker, start_date, end_date)
        data_origin = "Demo Dataset"
    else:
        raw_df = fetch_stock_data(ticker, start_date, end_date)
        data_origin = "Yahoo Finance"

    if raw_df is None or raw_df.empty:
        raise ValueError(
            "Unable to load stock data. If live download fails, try CSV mode or Demo mode."
        )

    cleaned_df = clean_stock_data(raw_df)
    if cleaned_df is None or cleaned_df.empty:
        raise ValueError("Data cleaning failed. Please verify the input data format.")

    enriched_df = calculate_all_indicators(cleaned_df)
    enriched_df = identify_signals(enriched_df)

    analysis_report = generate_analysis_report(enriched_df, ticker)
    signal_summary = get_signal_summary(enriched_df)
    quality_report = check_data_quality(cleaned_df)

    charts = create_all_visualizations(enriched_df, ticker)
    data_path = save_to_csv(cleaned_df, ticker, output_dir=OUTPUT_DIR)
    text_report_path = generate_text_report(analysis_report, ticker)
    json_report_path = generate_json_report(analysis_report, ticker)
    csv_report_path = generate_csv_report(enriched_df, ticker)
    pdf_report_path = generate_pdf_report(analysis_report, ticker, chart_paths=charts)

    latest = enriched_df.iloc[-1]
    previous = enriched_df.iloc[-2] if len(enriched_df) > 1 else latest
    change = float(latest["Close"] - previous["Close"])
    change_pct = float((change / previous["Close"]) * 100) if previous["Close"] else 0.0

    return {
        "ticker": ticker,
        "source": source,
        "data_origin": data_origin,
        "raw_data": raw_df,
        "cleaned_data": cleaned_df,
        "enriched_data": enriched_df,
        "analysis_report": analysis_report,
        "signal_summary": signal_summary,
        "quality_report": quality_report,
        "charts": charts,
        "report_paths": {
            "text": text_report_path,
            "json": json_report_path,
            "csv": csv_report_path,
            "pdf": pdf_report_path,
        },
        "data_path": data_path,
        "headline_metrics": {
            "current_price": float(latest["Close"]),
            "daily_change": change,
            "daily_change_pct": change_pct,
            "trend": analysis_report["trend"],
            "records": int(len(enriched_df)),
        },
    }
