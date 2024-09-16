MAX_STRATEGY_OHLC_TICKS = 500

class OHLC_INTERVAL_TOPIC:
    OHLC_1MIN = "ohlc_1min_"
    # OHLC_2MIN = "ohlc_2min_"
    # OHLC_3MIN = "ohlc_3min_"
    # OHLC_4MIN = "ohlc_4min_"
    OHLC_5MIN = "ohlc_5min_"
    
OHLC_INTERVAL_MAP = {
    OHLC_INTERVAL_TOPIC.OHLC_1MIN: '1 MIN',
    # OHLC_INTERVAL_TOPIC.OHLC_2MIN: '2 MIN',
    # OHLC_INTERVAL_TOPIC.OHLC_3MIN: '3 MIN',
    # OHLC_INTERVAL_TOPIC.OHLC_4MIN: '4 MIN',
    OHLC_INTERVAL_TOPIC.OHLC_5MIN: '5 MIN',
}

class OHLC_INTERVAL:
    OHLC_1MIN = "1 MIN"
    # OHLC_2MIN = "2 MIN"
    # OHLC_3MIN = "3 MIN"
    # OHLC_4MIN = "4 MIN"
    OHLC_5MIN = "5 MIN"

class LOT_SIZE_NEAREST_MULTIPLE:
    LOT_SIZE_MAP = {
        'NIFTY': 25,
        'BANKNIFTY': 15,
        'FINNIFTY': 50
    }
    NEAREST_MULTIPLE_MAP = {
        'NIFTY': 25,
        'BANKNIFTY': 15,
        'FINNIFTY': 50
    }

    