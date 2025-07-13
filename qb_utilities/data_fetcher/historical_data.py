from kiteconnect import KiteConnect
from qb_utilities.instruments.instruments import Instruments
from qb_utilities.users.user import User
import pandas as pd


#TODO: Move this code to utilities. Let's not get api key and access token from the strategy. DONE
class HistoricalDataFetcher:
    def __init__(self, exchange='NSE'):
        api_key, access_token = User.get_master_apikey_accesstoken()

        self.kite = KiteConnect(api_key=api_key)
        self.kite.set_access_token(access_token)
        #TODO Hari: To review this fetch_instruments.
        Instruments.fetch_instruments()


    #TODO: fetch_tf_data is a function that returns a dataframe for a specified time range and symbol sampled at a give timeframe. Done
    def fetch_tf_data(self, symbol, time_frame, start_date, end_date):
        instrument_data = Instruments.get_instrument_data_by_symbol(symbol)
        instrument_token = instrument_data.instrument_token
        historical_data = self.kite.historical_data(
            instrument_token,
            start_date,
            end_date,
            time_frame
        )
        if historical_data:
            historical_dataframe = pd.DataFrame(historical_data)
            historical_dataframe['date'] = pd.to_datetime(historical_dataframe['date'])
            historical_dataframe.set_index('date', inplace=True)
            print(f"historical data found for {symbol}.")
            return historical_dataframe #day_df,hist_df
        else:
            print(f"No historical data found for {symbol}.")
            return pd.DataFrame()


    def fetch_historical_data(self, symbol, start_date, end_date,time_frame):
        #time_frame = "5minute"
        instrument_data = Instruments.get_instrument_data_by_symbol(symbol)
        instrument_token = instrument_data.instrument_token
        hist_df = self.kite.historical_data(
            instrument_token,
            start_date,
            end_date,
            time_frame
        )
        hist_df = pd.DataFrame(hist_df)
        # Convert 'date' column to datetime and set it as index
        hist_df['date'] = pd.to_datetime(hist_df['date'])
        hist_df['date'] = hist_df['date'].dt.tz_localize(None)
        hist_df.set_index('date', inplace=True)

        hist_df['date_only'] = hist_df.index.date
        hist_df['date'] = hist_df.index
        return hist_df

   
