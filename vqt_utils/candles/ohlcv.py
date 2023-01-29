from vqt_utils.model.db_connector import DBConnector

class OHLCVCandle:
    """APIs to get OHLCV candle for live and history
    """

    def __init__(self, token, dt, open, high, low, close, volume):
        self.token = token
        self.datetime = dt
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
    
    # Save the 1 Minute timeframe from ticks to ohlc table
    @staticmethod
    def get_history_candles_by_token(token, interval, limit):
        """ Get the history candles for specified token for given interval

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        
        query = """
            SELECT time, instrument_token as token, open, close, high, low, volume
            FROM (
                SELECT TIME_BUCKET(%s, time)::timestamp time, instrument_token, 
                    FIRST(open, time) open, LAST(close, time) close, 
                    MIN(low) low, MAX(high) high, SUM(volume) as volume
                FROM ohlc_ticks
                WHERE instrument_token = %s
                GROUP BY TIME_BUCKET(%s, time), instrument_token
                ORDER BY time desc
                LIMIT %s
            ) temp
            ORDER BY time
        """
        param = (interval, token, interval, limit)
        return DBConnector.execute_query(query,param)
    
    # Save the 1 Minute timeframe from ticks to ohlc table
    @staticmethod
    def get_history_candles_for_given_range(token, range_start, range_end, interval, limit=None):
        """ Get the history candles for given date range and spectific token

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        
        query = """
            SELECT time, instrument_token as token, open, close, high, low, volume
            FROM (
                SELECT TIME_BUCKET(%s, time)::timestamp time, instrument_token, 
                    FIRST(open, time) open, LAST(close, time) close, 
                    MIN(low) low, MAX(high) high, SUM(volume) as volume
                FROM ohlc_ticks
                WHERE instrument_token = %s AND time >= %s and time <= %s 
                GROUP BY TIME_BUCKET(%s, time), instrument_token
                ORDER BY time desc
                LIMIT %s
            ) temp
            ORDER BY time
        """
        param = (interval, token, range_start, range_end, interval, limit)
        return DBConnector.execute_query(query,param)
    
    @staticmethod
    def get_live_candles_by_token(token, interval, limit=None):
        """ Get live candles from ticks

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        
        query = """
            SELECT timestamp as time, instrument_token as token, open, close, high, low, volume
            FROM (
                SELECT TIME_BUCKET(%s, last_trade_time)::timestamp timestamp, instrument_token, 
                    FIRST(last_price, last_trade_time) open, LAST(last_price, last_trade_time) close, 
                    MIN(last_price) low, MAX(last_price) high,
                    SUM(last_traded_quantity) as volume
                FROM live_ticks
                WHERE last_trade_time >= CURRENT_DATE and instrument_token = %s
                GROUP BY TIME_BUCKET(%s, last_trade_time), instrument_token
                ORDER BY timestamp desc
                LIMIT %s
            ) temp
            ORDER BY timestamp
        """

        param = (interval, token, interval, limit)

        ohlcv = DBConnector.fetchall(query, param)
        return ohlcv
