class WaitAndTradeType:
    INCREASEINPCT = 'increase-in-pct'
    DECREASEINPCT = 'decrease-in-pct'
    INCREASEINPT = 'increase-in-pt'
    DECREASEINPT = 'decrease-in-pt'


class StrategyType:
    INTRADAY = 'intraday'
    POSITIONAL = 'positional'


class EntryType:
    ATM_POINTS = 'atm-points'
    ATM_PERCENTAGE = 'atm-percentage'
    CLOSEST_PREMIUM = 'closest-premium'


class PriceType:
    POINTS = 'points'
    PERCENTAGE = 'percentage'


class TradeOptionType:
    TARGET = 'target'
    STOP_LOSS = ' stoploss'
    TRAIL = 'trail'


class ClosestPremiumType:
    APPROX = 'approx'
    GREATEROREQUAL = 'greater-or-equal'
    LESSEROREQUAL = 'lesser-or-equal'


class INDICES:
    NIFTY50 = "NIFTY 50"
    NIFTYBANK = "NIFTY BANK"
    NIFTYFIN = "NIFTY FIN"


class MultipleEntryType:
    REENTRY = 'reentry'
    REEXECUTE = "reexecute"
    WAITANDTRADE_REENTRY = 'wait_and_trade_reentry'
    WAITANDTRADE_REEXECUTE = 'wait_and_trade_reexecute'
