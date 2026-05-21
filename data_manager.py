import yfinance as yf
import pandas as pd
import os

class DataManager:
    def __init__(self, symbol, start_date, end_date):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.data_dir = "data"
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        self.file_path = os.path.join(self.data_dir, f"{symbol}_{start_date}_{end_date}.csv")

    def fetch_data(self):
        if os.path.exists(self.file_path):
            print(f"Loading data from {self.file_path}")
            df = pd.read_csv(self.file_path, index_col=0, parse_dates=True)
            df.index = pd.to_datetime(df.index).tz_localize(None)
            return df
        
        print(f"Fetching data for {self.symbol} from {self.start_date} to {self.end_date}")
        ticker = yf.Ticker(self.symbol)
        data = ticker.history(start=self.start_date, end=self.end_date)
        
        if data.empty:
            raise ValueError("No data fetched. Check symbol and dates.")
        
        # history() returns cleaner data, but let's be sure
        data = data[['Open', 'High', 'Low', 'Close', 'Volume']]
        data = data.apply(pd.to_numeric, errors='coerce')
        data = data.dropna()
        data.index = data.index.tz_localize(None)
            
        data.to_csv(self.file_path)
        return data

if __name__ == "__main__":
    dm = DataManager("AAPL", "2018-01-01", "2023-01-01")
    data = dm.fetch_data()
    print(data.head())
