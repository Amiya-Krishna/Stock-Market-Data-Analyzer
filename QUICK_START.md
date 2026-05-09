# QUICK START GUIDE
## Stock Market Data Analyzer - Get Started in 5 Minutes

---

## 1️⃣ Prerequisites (2 minutes)

```bash
# Check Python version (should be 3.8+)
python --version

# If Python is not installed, download from:
# https://www.python.org/downloads/
```

---

## 2️⃣ Installation (2 minutes)

### Windows

```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### macOS/Linux

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 3️⃣ Run the Application (1 minute)

```bash
# Run the main application
python main.py

# You'll be prompted:
# Enter stock ticker (default: AAPL): AAPL
# Enter start date YYYY-MM-DD (default: 2023-01-01): 2023-01-01
# Enter end date YYYY-MM-DD (default: 2024-01-01): 2024-01-01

# The application will:
# ✓ Fetch data
# ✓ Clean data
# ✓ Calculate indicators
# ✓ Generate analysis
# ✓ Create visualizations
# ✓ Generate reports
```

---

## 4️⃣ View Results

### Charts
```
Location: images/
Files:
  - AAPL_price_chart.png
  - AAPL_moving_average_chart.png
  - AAPL_rsi_chart.png
  - AAPL_macd_chart.png
  - AAPL_bollinger_bands_chart.png
  - AAPL_returns_distribution.png
  - AAPL_volume_chart.png
```

### Reports
```
Location: reports/
Files:
  - AAPL_analysis_report.txt (human-readable)
  - AAPL_analysis_report.json (data format)
  - AAPL_data_with_indicators.csv (spreadsheet)
```

### Data
```
Location: data/
Files:
  - AAPL_data.csv (downloaded stock data)
  - outputs/ (analysis outputs)
```

---

## Sample Output

```
================================================================================
STOCK MARKET DATA ANALYZER
================================================================================

Enter stock ticker (default: AAPL): AAPL
Enter start date YYYY-MM-DD (default: 2023-01-01): 
Enter end date YYYY-MM-DD (default: 2024-01-01): 

================================================================================
Fetching Data for AAPL
================================================================================
Step 1: Fetching historical stock data...
✓ Successfully fetched 252 records

Step 2: Cleaning and validating data...
✓ Data cleaned successfully

Step 3: Calculating technical indicators...
✓ Technical indicators calculated

Step 4: Generating analysis...
✓ Analysis generated

================================================================================
CURRENT SIGNALS
================================================================================
SMA Signal: BUY
RSI Signal: NEUTRAL
Trend: Strong Uptrend

================================================================================
ANALYSIS SUMMARY
================================================================================
Current Price:        $189.95
Total Return:         52.12%
Volatility:           28.45%
Sharpe Ratio:         1.2451
Max Drawdown:         -18.32%
```

---

## Common Stocks to Try

| Ticker | Company | Use Case |
|--------|---------|----------|
| AAPL | Apple | Tech giant |
| MSFT | Microsoft | Software |
| GOOGL | Google | Big Tech |
| AMZN | Amazon | E-commerce |
| TSLA | Tesla | Electric vehicles |
| NVDA | Nvidia | AI/GPU |
| META | Meta | Social media |
| JPM | JPMorgan | Banking |
| JNJ | Johnson & Johnson | Healthcare |

---

## Troubleshooting

### Error: "No module named 'yfinance'"
```bash
pip install yfinance
```

### Error: "No data found for ticker"
- Check ticker is spelled correctly (use UPPERCASE)
- Verify the date range is valid (not in future)
- Try a different ticker

### Error: "ModuleNotFoundError"
```bash
# Make sure virtual environment is activated
# Then reinstall:
pip install -r requirements.txt
```

### Virtual Environment Not Working?
```bash
# Deactivate and try again
deactivate

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

---

## Next Steps

1. **Explore Different Stocks:** Try different tickers and date ranges
2. **Read Reports:** Check the generated .txt reports for insights
3. **Analyze Charts:** Open the PNG files in images/ folder
4. **Modify Code:** Edit src/config.py to change indicator periods
5. **Extend Project:** Add more features from docs/

---

## Getting Help

- ✓ Read README.md for full documentation
- ✓ Check docs/INTERVIEW_PREP.md for questions and answers
- ✓ Review src/ files for code documentation
- ✓ Search online for specific errors

---

## Success Checklist

- ✅ Python 3.8+ installed
- ✅ Virtual environment created and activated
- ✅ Dependencies installed (`pip install -r requirements.txt`)
- ✅ Run `python main.py`
- ✅ Charts generated in images/ folder
- ✅ Reports generated in reports/ folder
- ✅ Analysis complete!

---

**That's it! You're ready to analyze stocks! 📈**
