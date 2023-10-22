from qb_utilities.model.db_connector import DBConnector
from datetime import datetime
from qb_utilities.logger.logger import logging
from qb_utilities.qb_broker_login.zerodha.zerodha_login import QBZerodhaLogin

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
            SELECT date, instrument_token as token, _open as open, _close as close, high, low, volume
            FROM (
                SELECT date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min' as date,
                    instrument_token, 
                    (array_agg(open ORDER BY time ASC))[1] as _open,
                    (array_agg(close ORDER BY time DESC))[1] as _close,
                    MIN(low) low, MAX(high) high, SUM(volume) as volume
                FROM ohlc_ticks
                WHERE instrument_token = %s AND time >= %s and time <= %s 
                GROUP BY date_trunc('hour', time) + date_part('minute', time)::int / %s * interval '%s min' , instrument_token
                ORDER BY date desc
                LIMIT %s
            ) temp
            ORDER BY date
        """
        param = (interval, interval, token, range_start,
                 range_end, interval, interval, limit)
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

    @staticmethod
    def validate_ohlc_candles(token, candles1, candles2):

        cmp_candles = {}
        keys = ['open', 'high', 'close', 'low']
        for candle in candles1:
            dt: datetime = candle['date']
            dt = dt.replace(tzinfo=None)
            cmp_candles[dt] = {}
            cmp_candles[dt]['candles1'] = candle
            cmp_candles[dt]['candles2'] = None

        """Move the QB live candles to dict with the key of datetime
        """
        for candle in candles2:
            dt: datetime = candle['date']
            dt = dt.replace(tzinfo=None)
            if cmp_candles.get(dt) == None:
                cmp_candles[dt] = {}
                cmp_candles[dt]['candles1'] = None
            cmp_candles[dt]['candles2'] = candle

        total_candles = 0
        missing_candles = 0
        invalid_candles = 0

        report_csv = []
        report_csv.append(['token', 'interval', 'time',
                          'status', 'err', 'candle1', 'compare_with'])

        """Compare the two candle values
        """
        for dt in cmp_candles:
            total_candles = total_candles + 1
            ohlc1 = cmp_candles[dt]['candles1']
            ohlc2 = cmp_candles[dt]['candles2']

            if ohlc1 is None:
                missing_candles = missing_candles+1
                invalid_candles = invalid_candles+1
                logging.debug(
                    f'Critical : There is no qb candle generate on {dt}')
                report_csv.append([token, dt, 'invalid', 'qb is none', f"",
                                   f"{ohlc2['open']},  {ohlc2['high']},  {ohlc2['low']},  {ohlc2['close']}"])
                continue

            if ohlc2 is None:
                missing_candles = missing_candles+1
                invalid_candles = invalid_candles+1
                logging.debug(
                    f'Critical : There is no zerdha candle generate on {dt}')
                report_csv.append([token, dt, 'invalid', 'zerodha none',
                                   f"{ohlc1['open']},  {ohlc1['high']},  {ohlc1['low']},  {ohlc1['close']}", ""])
                continue

            err = []
            for key in keys:
                if float(ohlc1[key]) != float(ohlc2[key]):
                    err.append(key)

            if len(err):
                invalid_candles = invalid_candles+1
                report_csv.append([
                    token, dt, 'invalid', err,
                    f"{ohlc1['open']},  {ohlc1['high']},  {ohlc1['low']},  {ohlc1['close']}",
                    f"{ohlc2['open']},  {ohlc2['high']},  {ohlc2['low']},  {ohlc2['close']}"
                ])
            else:
                report_csv.append([
                    token, dt, 'valid', err, 
                    f"{ohlc1['open']},  {ohlc1['high']},  {ohlc1['low']},  {ohlc1['close']}",
                    f"{ohlc2['open']},  {ohlc2['high']},  {ohlc2['low']},  {ohlc2['close']}"
                ])

        return {
            'total_candles': total_candles,
            'invalid_candles': invalid_candles,
            'missing_candles': missing_candles,
            'report': report_csv
        }

    @staticmethod
    def get_last_candle_generate_for_token(token):
        query = """
            SELECT * FROM ohlc_ticks WHERE instrument_token = %s ORDER BY time desc LIMIT 1
        """
        print('token : ',token)
        param = (token, )
        ohlcv = DBConnector.fetchone(query, param)
        return ohlcv

    @staticmethod
    def pull_candle_from_kite(token, start_time, end_time):

        broker_handle = QBZerodhaLogin.get_instance().get_broker_handle()

        kite_candles = broker_handle.historical_data(
            token, start_time, end_time, 'minute')

        params = ()
        param_template = ""

        for kite_candle in kite_candles:
            dt = kite_candle['date'].replace(tzinfo=None)
            params = params + (
                dt,
                token,
                kite_candle['open'],
                kite_candle['high'],
                kite_candle['low'],
                kite_candle['close'],
                kite_candle['volume'],
            )
            param_template = param_template + "(%s, %s, %s, %s, %s, %s, %s),"

        param_template = param_template[:-1]

        query = """
            INSERT INTO ohlc_ticks (time, instrument_token, open, high, low, close, volume)
            VALUES
        """ + param_template

        ohlcv = DBConnector.execute_query(query, params)
        print(ohlcv)