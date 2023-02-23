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
    def get_history_candles_by_token(token: int, interval, limit: int):
        """ Get the history candles for specified token for given interval

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        
        if type(interval) == str:
            interval = int(interval.split(' ')[0])
        
        # date_trunc('hour', now()) + date_part('minute', now())::int / 1 * interval '1 min'
        query = """
                SELECT time, instrument_token as token, _open as open, _close as close, high, low, volume
                FROM (
                    SELECT date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min' as time,
                        instrument_token, 
                        (array_agg(open ORDER BY time ASC))[1] as _open,
                        (array_agg(close ORDER BY time DESC))[1] as _close,
                        MIN(low) low, MAX(high) high, SUM(volume) as volume
                    FROM ohlc_ticks
                    WHERE instrument_token = %s
                    GROUP BY date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min', instrument_token
                    ORDER BY time desc
                    LIMIT %s
                ) temp
                ORDER BY time
        """
        param = (interval, interval, token, interval, interval, limit)
        return DBConnector.execute_query(query, param)

    # Save the 1 Minute timeframe from ticks to ohlc table
    @staticmethod
    def get_history_candles_for_given_range(token, range_start, range_end, interval: int, limit=None):
        """ Get the history candles for given date range and spectific token

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        if type(interval) == str:
            interval = int(interval.split(' ')[0])
        query = """
            SELECT time, instrument_token as token, _open as open, _close as close, high, low, volume
            FROM (
                SELECT date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min' as time,
                    instrument_token, 
                    (array_agg(open ORDER BY time ASC))[1] as _open,
                    (array_agg(close ORDER BY time DESC))[1] as _close,
                    MIN(low) low, MAX(high) high, SUM(volume) as volume
                FROM ohlc_ticks
                WHERE instrument_token = %s AND time >= %s and time <= %s 
                GROUP BY date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min' , instrument_token
                ORDER BY time desc
                LIMIT %s
            ) temp
            ORDER BY time
        """
        param = (interval, interval, token, range_start, range_end, interval, interval, limit)
        return DBConnector.execute_query(query, param)

    @staticmethod
    def get_live_candles_by_token(token, interval, limit=None):
        """ Get live candles from ticks

        Args:
            token (number): instrument token
            interval (string): OHLC_Interval
            limit (number): limit
        """
        if type(interval) == str:
            interval = int(interval.split(' ')[0])
        query = """
            SELECT timestamp as time, instrument_token as token, _open as open, _close as close, high, low, volume
            FROM (
                SELECT date_trunc('hour', last_trade_time) + date_part('minute', last_trade_time)::int / %s * interval '%s min' as timestamp,
                    instrument_token, 
                    (array_agg(last_price ORDER BY last_trade_time ASC))[1] as _open,
                    (array_agg(last_price ORDER BY last_trade_time DESC))[1] as _close,
                    MIN(last_price) low, MAX(last_price) high,
                    SUM(last_traded_quantity) as volume
                FROM live_ticks
                WHERE last_trade_time >= CURRENT_DATE and instrument_token = %s
                GROUP BY date_trunc('hour', last_trade_time) + date_part('minute', last_trade_time)::int / %s * interval '%s min', instrument_token
                ORDER BY timestamp desc
                LIMIT %s
            ) temp
            ORDER BY timestamp
        """

        param = (interval, interval, token, interval, interval, limit)

        ohlcv = DBConnector.fetchall(query, param)
        return ohlcv
