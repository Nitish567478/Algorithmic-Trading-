import backtrader as bt

class EMA_RSI_Strategy(bt.Strategy):
    params = (
        ('ema_fast', 10),
        ('ema_slow', 30),
        ('rsi_period', 14),
        ('rsi_mid', 50),
        ('atr_period', 14),
        ('atr_multiplier', 3.0),
    )

    def __init__(self):
        self.ema_f = bt.indicators.EMA(period=self.params.ema_fast)
        self.ema_s = bt.indicators.EMA(period=self.params.ema_slow)
        self.rsi = bt.indicators.RSI(period=self.params.rsi_period)
        self.atr = bt.indicators.ATR(period=self.params.atr_period)
        
        self.crossover = bt.indicators.CrossOver(self.ema_f, self.ema_s)
        
        self.order = None
        self.buyprice = None

    def log(self, txt, dt=None):
        dt = dt or self.datas[0].datetime.date(0)
        # print(f'{dt.isoformat()}, {txt}')

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'BUY EXECUTED, Price: {order.executed.price:.2f}, Cost: {order.executed.value:.2f}, Comm {order.executed.comm:.2f}')
                self.buyprice = order.executed.price
            else:
                self.log(f'SELL EXECUTED, Price: {order.executed.price:.2f}, Cost: {order.executed.value:.2f}, Comm {order.executed.comm:.2f}')

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

        self.order = None

    def next(self):
        if self.order:
            return

        if not self.position:
            # Entry: Crossover + RSI
            if self.crossover > 0 and self.rsi > self.params.rsi_mid:
                self.log(f'BUY CREATE, {self.datas[0].close[0]:.2f}')
                self.order = self.buy()
        else:
            # Exit: Cross Down or Trailing Stop
            stop_loss = self.buyprice - (self.atr[0] * self.params.atr_multiplier)
            if self.datas[0].close[0] < stop_loss or self.crossover < 0:
                self.log(f'SELL CREATE, {self.datas[0].close[0]:.2f}')
                self.order = self.sell()
