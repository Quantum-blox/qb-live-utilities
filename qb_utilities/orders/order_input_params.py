from qb_utilities.constants.Segment import Segment
from qb_utilities.constants.ProductType import ProductType
from qb_utilities.constants.OrderType import OrderType


class OrderInputParams:
    def __init__(
        self,
        category,
        strikes,
        expiry,
        instrument,
        tradingsymbol,
        user_id,
        trade_id,
        strategy_id,
        instrument_token,
        wait_for_limit=True,
        best_fill=False,
    ):
        self.exchange = "NSE"  # default
        self.isFnO = False
        self.strike_price = strikes
        self.expiry = expiry
        self.instrument = instrument
        self.segment = Segment.EQUITY  # default
        self.product_type = ProductType.MIS  # default
        self.tradingsymbol = tradingsymbol
        self.direction = ""
        self.order_type = None  # One of the values of ordermgmt.OrderType
        self.qty = 0
        self.price = 0.0
        self.trigger_price = 0  # Applicable in case of SL order
        self.category = category
        self.strategy_id = strategy_id
        self.trade_id = trade_id
        self.user_id = user_id
        self.instrument_token = instrument_token
        self.wait_for_limit = wait_for_limit
        self.best_fill = best_fill

    def isEntryOrder(self):
        return self.is_entry_order

    def __str__(self):
        return (
            "symbol="
            + str(self.tradingsymbol)
            + ", exchange="
            + self.exchange
            +", strike_price="
            + str(self.strike_price)
            +", expiry="
            + str(self.expiry)
            +", instrument="
            + str(self.instrument)
            + ", product_type="
            + self.product_type
            + ", segment="
            + self.segment
            + ", direction="
            + self.direction
            + ", order_type="
            + self.order_type
            + ", qty="
            + str(self.qty)
            + ", price="
            + str(self.price)
            + ", trigger_price="
            + str(self.trigger_price)
            + ", isFnO="
            + str(self.isFnO)
            + ", category="
            + str(self.category)
        )
