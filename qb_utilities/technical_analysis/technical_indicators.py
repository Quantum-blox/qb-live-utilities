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
        df["supertrend_direction"] = 1  # Assume an initial uptrend

        for i in range(1, len(df)):
            if np.isnan(df.iloc[i - 1]["supertrend"]):
                df.at[df.index[i], "supertrend"] = df.at[df.index[i], "lowerband"]
                df.at[df.index[i], "supertrend_direction"] = 1
            else:
                prev_trend = df.iloc[i - 1]["supertrend"]
                prev_direction = df.iloc[i - 1]["supertrend_direction"]

                if prev_direction == 1:
                    if df.iloc[i]["close"] < prev_trend:
                        df.at[df.index[i], "supertrend_direction"] = -1
                        df.at[df.index[i], "supertrend"] = df.at[df.index[i], "upperband"]
                    else:
                        df.at[df.index[i], "supertrend_direction"] = 1
                        df.at[df.index[i], "supertrend"] = max(df.at[df.index[i], "lowerband"], prev_trend)

                elif prev_direction == -1:
                    if df.iloc[i]["close"] > prev_trend:
                        df.at[df.index[i], "supertrend_direction"] = 1
                        df.at[df.index[i], "supertrend"] = df.at[df.index[i], "lowerband"]
                    else:
                        df.at[df.index[i], "supertrend_direction"] = -1
                        df.at[df.index[i], "supertrend"] = min(df.at[df.index[i], "upperband"], prev_trend)
        
        df["upperband"] = df["upperband"].round(2)
        df["lowerband"] = df["lowerband"].round(2)
        df["supertrend"] = df["supertrend"].round(2)

        return df
    

    def calculate_donchian_channel(self,df, period=20, offset=1):
        df["donchian_channel_high"] = df["high"].rolling(window=period).max().round(2)
        df["donchian_channel_low"] = df["low"].rolling(window=period).min().round(2)

        df["donchian_offset_high"] = df["donchian_channel_high"].shift(offset)
        df["donchian_offset_low"] = df["donchian_channel_low"].shift(offset)

        df.reset_index(drop=True, inplace=True)

        df["dc_trend"] = 0

        for i in range(offset + period, len(df)):
            curr_high = df.iloc[i]["donchian_offset_high"]
            curr_low = df.iloc[i]["donchian_offset_low"]
            prev_high = df.iloc[i - 1]["donchian_offset_high"]
            prev_low = df.iloc[i - 1]["donchian_offset_low"]
            prev_trend = df.iloc[i - 1]["dc_trend"]

            trend = 0

            if pd.notna(curr_high) and pd.notna(prev_high):
                if curr_high > prev_high and curr_low >= prev_low:
                    trend = 1  # Uptrend
                elif curr_low < prev_low and curr_high <= prev_high:
                    trend = -1  # Downtrend
                elif prev_trend == 1 and curr_high < prev_high and curr_low == prev_low:
                    trend = 0  # Trend break (weakened uptrend)
                elif prev_trend == -1 and curr_low > prev_low and curr_high == prev_high:
                    trend = 0  # Trend break (weakened downtrend)
                elif prev_trend == 1 and curr_high == prev_high and curr_low == prev_low:
                    trend = 1  # Flat uptrend continuation
                elif prev_trend == -1 and curr_high == prev_high and curr_low == prev_low:
                    trend = -1  # Flat downtrend continuation
                else:
                    trend = prev_trend  # Carry forward

            df.at[i, "dc_trend"] = trend
        
        return df
