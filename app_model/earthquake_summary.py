import pandas as pd

class EarthquakeSummary:
    def __init__(self, data):
        self.data = data
    def count_by_day(self):
        dates =pd.to_datetime(self.data["time"]).dt.strftime("%Y-%m-%d")
        return dates.value_counts()
    def count_earthquakes_by_day(self):
        dates = pd.to_datetime(self.data["time"]).dt.strftime("%Y-%m-%d")
        is_strong = self.data["mag"] >= 5.0
        return is_strong.groupby(dates).sum()