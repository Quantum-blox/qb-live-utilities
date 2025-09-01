
class ExitReason:
    STOPLOSS_HIT ="Stoploss Hit"
    STRATEGY_END_TIME = "Intraday Exit"
    EXPIRY_CLOSE = "Expiry Close"

class BarType:
    ON_BAR_COMPLETE = "on_bar_complete"
    ON_BAR_PROGRESS = "on_bar_progress"


class OpenType:
    ABOVE = "above"
    BELOW = "below"
    INSIDE = "inside"
    HANGING_ABOVE = "hanging_above"
    HANGING_BELOW = "hanging_below"

class CandleType:
    HANGING_ABOVE = "hanging_above"
    HANGING_BELOW = "hanging_below"
    BEARISH = "bearish"
    BULLISH = "bullish"

class TradeDirection:
    LONG = "long"
    SHORT = "short"
    NEUTRAL = "neutral"

class BreakoutType:
    BREAK_HIGH = "break range high"
    BREAK_LOW = "break range low"
    NO_BREAK = "no break"

class StopLoss:
    SL_PERCENTAGE =0.5
    OPTIONS_SL_PERCENTAGE=50
class Lot:
    LOT_SIZE = 150

class Interval:
    STRIKE_INTERVAl = 50

