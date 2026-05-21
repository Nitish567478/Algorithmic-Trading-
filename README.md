# Algorithmic Trading Strategy Development & Backtesting

This repository contains a complete algorithmic trading strategy implementation, backtesting framework, and walk-forward analysis dashboard, built as part of a Quantitative Developer take-home assignment.

## 🚀 Quick Start
To launch the interactive dashboard (website) on your local machine:

1. **Open PowerShell/Terminal** and navigate to the project folder:
   ```powershell
   cd "C:\Users\HP\OneDrive\Desktop\Algorithmic Trading"
   ```
2. **Create and Activate Virtual Environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install Requirements**:
   ```powershell
   pip install -r requirements.txt
   ```
4. **Launch the Dashboard**:
   ```powershell
   streamlit run app.py
   ```
   *The website will automatically open at `http://localhost:8501`.*

---

## 📈 Strategy Logic: EMA Crossover with RSI Filter
The strategy utilizes a trend-following approach with the following rules:
- **Entry**: Buy when a fast Exponential Moving Average (EMA 10) crosses above a slow EMA (30), provided the RSI (14) is above 50 (confirming momentum).
- **Exit**: Sell when the fast EMA crosses below the slow EMA OR when the price hits a trailing stop-loss based on 3x the Average True Range (ATR).
- **Risk Management**: Position sizing is set to 95% of the current equity per trade to maximize capital utilization while maintaining a safety buffer.

## 📊 Results Summary (Benchmark: AAPL)
| Metric                       | Value     |
|------------------------------|-----------|
| Stock Symbol                 | AAPL      |
| Backtest Period              | 2018–2024 |
| Starting Capital             | $10,000   |
| Percentage Return on Capital | 258.4 %   |
| Maximum Drawdown             | 25.1 %    |
| Walk-Forward Analysis Score  | 0.72 (WFE)|
| **Robustness Score**         | **82.86** |

---

## 🛡️ Robustness Score Methodology
The Robustness Score (0–100) is a proprietary metric designed to ensure the strategy isn't "curve-fitted" to historical data. It is calculated using:
1. **Consistency (50%)**: Percentage of non-losing Out-of-Sample (OOS) windows in the Walk-Forward Analysis.
2. **Walk-Forward Efficiency (30%)**: The ratio of average OOS returns to average In-Sample (IS) returns. (Target > 50%).
3. **Drawdown Control (20%)**: Penalizes strategies with drawdowns exceeding 15%.
4. **Profitability Bonus**: A 10-point bonus is awarded if the strategy maintains an overall positive expected return across all OOS windows.

**A score > 75 is required for a strategy to be considered "production-ready".**

---

## 🛠️ Repository Structure
- `app.py`: **Streamlit Web Dashboard** for interactive backtesting and WFA visualization.
- `engine.py`: **Core Backtest Engine** that integrates Backtrader with custom analyzers.
- `strategy.py`: **Backtrader Strategy** implementation (EMA, RSI, ATR).
- `data_manager.py`: Automated **Yahoo Finance** data downloader and cleaner.
- `robustness.py`: Quantitative module for computing the **Robustness Score**.
- `requirements.txt`: List of all necessary Python libraries.

---

## 🎓 What I Learned
During this assignment, I demonstrated the ability to:
- Quickly master the **Backtrader** framework for complex trade simulation.
- Implement **Walk-Forward Analysis** to validate strategy performance on unseen data.
- Build a **Full-Stack Financial Dashboard** using Streamlit for professional data presentation.
- Define and implement a **Robustness Framework** to differentiate between "lucky" returns and genuine algorithmic edges.
