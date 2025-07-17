import numpy as np
import pandas as pd


class TechnicalIndicators:

    def __init__(self):
        pass

    
    def calculate_ATR(self,df, period=10):
        high_low = df["high"] - df["low"]
        high_close = np.abs(df["high"] - df["close"].shift(1))
        low_close = np.abs(df["low"] - df["close"].shift(1))
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df["ATR"] = true_range.rolling(window=period).mean().round(2)
        return df

    def calculate_supertrend(self, df, factor=3.0):
        df = self.calculate_ATR(df)
        df["upperband"] = (df["high"] + df["low"]) / 2 + (factor * df["ATR"])
        df["lowerband"] = (df["high"] + df["low"]) / 2 - (factor * df["ATR"])

        df["supertrend"] = np.nan
        df["direction"] = 1  # Assume an initial uptrend

        for i in range(1, len(df)):
            if np.isnan(df.iloc[i - 1]["supertrend"]):
                df.at[df.index[i], "supertrend"] = df.at[df.index[i], "lowerband"]
                df.at[df.index[i], "direction"] = 1
            else:
                prev_trend = df.iloc[i - 1]["supertrend"]
                prev_direction = df.iloc[i - 1]["direction"]

                if prev_direction == 1:
                    if df.iloc[i]["close"] < prev_trend:
                        df.at[df.index[i], "direction"] = -1
                        df.at[df.index[i], "supertrend"] = df.at[df.index[i], "upperband"]
                    else:
                        df.at[df.index[i], "direction"] = 1
                        df.at[df.index[i], "supertrend"] = max(df.at[df.index[i], "lowerband"], prev_trend)

                elif prev_direction == -1:
                    if df.iloc[i]["close"] > prev_trend:
                        df.at[df.index[i], "direction"] = 1
                        df.at[df.index[i], "supertrend"] = df.at[df.index[i], "lowerband"]
                    else:
                        df.at[df.index[i], "direction"] = -1
                        df.at[df.index[i], "supertrend"] = min(df.at[df.index[i], "upperband"], prev_trend)
        
        df["upperband"] = df["upperband"].round(2)
        df["lowerband"] = df["lowerband"].round(2)
        df["supertrend"] = df["supertrend"].round(2)

        return df
    
    def calculate_donchian_channel(self, df, period=20,offset=1):
        df["donchian_channel_high"] = df["high"].rolling(window=period).max()
        df["donchian_channel_low"] = df["low"].rolling(window=period).min()
        df["donchian_channel_middle"] = ((df["donchian_channel_high"] + df["donchian_channel_low"]) / 2).round(2)
        df["donchain_offset"] = df['donchian_channel_middle'].shift(offset)
        return df