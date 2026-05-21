import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from engine import BacktestEngine
from robustness import calculate_robustness
import datetime

st.set_page_config(page_title="Algo Trading Backtester", layout="wide")

st.title("📈 Algorithmic Trading Strategy Dashboard")
st.markdown("""
This dashboard allows you to backtest an EMA Crossover strategy with RSI confirmation and ATR trailing stops.
It also performs Walk-Forward Analysis and computes a Robustness Score.
""")

# Sidebar inputs
st.sidebar.header("Configuration")
symbol = st.sidebar.text_input("Stock Symbol", value="AAPL")
start_date = st.sidebar.date_input("Start Date", value=datetime.date(2018, 1, 1))
end_date = st.sidebar.date_input("End Date", value=datetime.date(2024, 1, 1))
initial_capital = st.sidebar.number_input("Starting Capital", value=10000.0)

st.sidebar.header("Strategy Parameters")
ema_fast = st.sidebar.slider("EMA Fast", 5, 20, 9)
ema_slow = st.sidebar.slider("EMA Slow", 21, 100, 21)
rsi_mid = st.sidebar.slider("RSI Mid Point", 30, 70, 50)
atr_multiplier = st.sidebar.slider("ATR Multiplier", 1.0, 5.0, 3.0)

if st.sidebar.button("Run Analysis"):
    with st.spinner("Running Backtest and WFA..."):
        engine = BacktestEngine(symbol, str(start_date), str(end_date), cash=initial_capital)
        
        # 1. Single Backtest
        params = {
            'ema_fast': ema_fast,
            'ema_slow': ema_slow,
            'rsi_mid': rsi_mid,
            'atr_multiplier': atr_multiplier
        }
        res = engine.run_backtest(strategy_params=params)
        
        # 2. WFA
        wfa_res = engine.walk_forward_analysis()
        
        # 3. Robustness Score
        robustness_score = calculate_robustness(wfa_res, res['drawdown'])
        
        # Display Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Final Value", f"${res['end_value']:,.2f}")
        col2.metric("Return on Capital", f"{(res['end_value']/initial_capital - 1)*100:.2f}%")
        col3.metric("Max Drawdown", f"{res['drawdown']:.2f}%")
        col4.metric("Robustness Score", f"{robustness_score:.2f}")
        
        if robustness_score > 75:
            st.success("✅ Robustness Score > 75: Strategy is considered robust!")
        else:
            st.warning("⚠️ Robustness Score <= 75: Strategy might be overfitted or inconsistent.")
            
        # Charts
        st.subheader("Performance Over Time")
        # Backtrader doesn't easily export the equity curve to a simple dataframe without more work.
        # For the sake of the demo, let's plot the stock price and some indicators.
        data = engine.data_df
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(data.index, data['Close'], label='Close Price', alpha=0.5)
        ax.set_title(f"{symbol} Price History")
        ax.legend()
        st.pyplot(fig)
        
        # WFA Results Table
        st.subheader("Walk-Forward Analysis Results")
        wfa_df = pd.DataFrame(wfa_res)
        st.table(wfa_df)
        
        # Detailed Metrics
        st.subheader("Detailed Trade Metrics")
        trades = res['trades']
        if trades:
            t_col1, t_col2, t_col3 = st.columns(3)
            # Safe access to nested dictionary
            total_trades = trades.get('total', {}).get('total', 0)
            won_trades = trades.get('won', {}).get('total', 0)
            lost_trades = trades.get('lost', {}).get('total', 0)
            
            t_col1.write(f"Total Trades: {total_trades}")
            t_col2.write(f"Won: {won_trades}")
            t_col3.write(f"Lost: {lost_trades}")
            
            win_rate = (won_trades / total_trades * 100) if total_trades > 0 else 0
            st.write(f"Win Rate: {win_rate:.2f}%")

else:
    st.info("Click 'Run Analysis' to start the backtesting process.")
