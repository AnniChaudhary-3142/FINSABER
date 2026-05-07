from backtest.strategy.selection.base_selector import BaseSelector


class SectorSelector(BaseSelector):
    """Return a fixed list of tickers for every rolling window.

    Used for sector-based setups (e.g. Nifty IT, Nifty Bank) where the
    constituents are known up-front and we don't want any dynamic
    selection logic between windows.
    """

    def __init__(self, tickers):
        super().__init__()
        if not isinstance(tickers, list) or not all(isinstance(t, str) for t in tickers):
            raise ValueError("tickers must be a list of strings")
        self.tickers = tickers

    def select(self, data_loader, start_date, end_date):
        if data_loader is None:
            return self.tickers
        available = set(data_loader.get_tickers_list())
        return [t for t in self.tickers if t in available] or self.tickers
