import backtrader as bt
import pandas as pd
from strategy import EMA_RSI_Strategy
from data_manager import DataManager
import datetime

class BacktestEngine:
    def __init__(self, symbol, start_date, end_date, cash=10000.0, commission=0.001):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.cash = cash
        self.commission = commission
        
        dm = DataManager(symbol, start_date, end_date)
        self.data_df = dm.fetch_data()

    def run_backtest(self, strategy_params=None, data_slice=None):
        cerebro = bt.Cerebro()
        
        if data_slice is not None:
            data = bt.feeds.PandasData(dataname=data_slice)
        else:
            data = bt.feeds.PandasData(dataname=self.data_df)
            
        cerebro.adddata(data)
        
        if strategy_params:
            cerebro.addstrategy(EMA_RSI_Strategy, **strategy_params)
        else:
            cerebro.addstrategy(EMA_RSI_Strategy)
            
        cerebro.broker.setcash(self.cash)
        cerebro.broker.setcommission(commission=self.commission)
        cerebro.addsizer(bt.sizers.PercentSizer, percents=95)
        
        cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
        
        results = cerebro.run()
        strat = results[0]
        
        return {
            'end_value': cerebro.broker.getvalue(),
            'return': strat.analyzers.returns.get_analysis().get('rtot', 0),
            'sharpe': strat.analyzers.sharpe.get_analysis().get('sharperatio', 0),
            'drawdown': strat.analyzers.drawdown.get_analysis().get('max', {}).get('drawdown', 0),
            'trades': strat.analyzers.trades.get_analysis()
        }

    def walk_forward_analysis(self, train_delta_years=2, test_delta_months=6):
        # Implementation of WFA
        # This is a bit complex, let's simplify for the assignment
        # We will split data into segments
        results = []
        
        current_start = self.data_df.index[0]
        end_total = self.data_df.index[-1]
        
        while True:
            train_end = current_start + pd.DateOffset(years=train_delta_years)
            test_end = train_end + pd.DateOffset(months=test_delta_months)
            
            if test_end > end_total:
                break
                
            # Train period (Optimization)
            train_data = self.data_df[current_start:train_end]
            
            # Test period (OOS) with Warmup
            # We need ~200 days of warmup for the trend EMA
            warmup_start = train_end - pd.DateOffset(months=10) # ~200 trading days
            if warmup_start < current_start:
                warmup_start = current_start
            
            test_data_with_warmup = self.data_df[warmup_start:test_end]
            
            # Simple Optimization: try a few EMA combinations
            best_params = {'ema_fast': 20, 'ema_slow': 50}
            best_sharpe = -float('inf')
            
            for fast in [10, 20]:
                for slow in [40, 50, 100]:
                    if fast >= slow: continue
                    res = self.run_backtest(strategy_params={'ema_fast': fast, 'ema_slow': slow}, data_slice=train_data)
                    if res['sharpe'] and res['sharpe'] > best_sharpe:
                        best_sharpe = res['sharpe']
                        best_return = res['return']
                        best_params = {'ema_fast': fast, 'ema_slow': slow}
            
            # Test on OOS
            oos_res = self.run_backtest(strategy_params=best_params, data_slice=test_data_with_warmup)
            results.append({
                'window': f"{train_end.date()} to {test_end.date()}",
                'params': best_params,
                'is_sharpe': best_sharpe,
                'is_return': best_return,
                'oos_return': oos_res['return'],
                'oos_drawdown': oos_res['drawdown']
            })
            
            current_start = current_start + pd.DateOffset(months=test_delta_months)
            
        return results

if __name__ == "__main__":
    engine = BacktestEngine("AAPL", "2018-01-01", "2024-01-01")
    print("Running Backtest...")
    res = engine.run_backtest()
    print(f"Final Value: {res['end_value']:.2f}")
    
    print("\nRunning WFA...")
    wfa_res = engine.walk_forward_analysis()
    for r in wfa_res:
        print(r)
