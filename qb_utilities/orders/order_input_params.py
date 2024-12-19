
from qb_utilities.constants.Segment import Segment
from qb_utilities.constants.ProductType import ProductType

class OrderInputParams:
  def __init__(self, tradingsymbol, user_id, trading_id, strategy_id):
    self.exchange = "NSE" # default
    self.isFnO = False
    self.segment = Segment.EQUITY # default
    self.product_type = ProductType.MIS # default
    self.tradingsymbol = tradingsymbol
    self.direction = ""
    self.order_type = "" # One of the values of ordermgmt.OrderType
    self.qty = 0
    self.price = 0
    self.trigger_price = 0 # Applicable in case of SL order
    self.is_entry_order = True   
    self.strategy_id = strategy_id
    self.trading_id = trading_id
    self.user_id = user_id

  def isEntryOrder(self):
    return self.is_entry_order

  def __str__(self):
    return "symbol=" + str(self.tradingsymbol) + ", exchange=" + self.exchange \
      + ", product_type=" + self.product_type + ", segment=" + self.segment \
      + ", direction=" + self.direction + ", order_type=" + self.order_type \
      + ", qty=" + str(self.qty) + ", price=" + str(self.price) + ", trigger_price=" + str(self.trigger_price) \
      + ", isFnO=" + str(self.isFnO)
