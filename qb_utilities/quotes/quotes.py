from qb_utilities.logger.logger import logging

class Quotes:
  
  def __init__(self, tradingsymbol):
    self.tradingsymbol = tradingsymbol
    self.lastTradedPrice = 0
    self.lastTradedQuantity = 0
    self.avgTradedPrice = 0
    self.volume = 0
    self.totalBuyQuantity = 0
    self.totalSellQuantity = 0
    self.open = 0
    self.high = 0
    self.low = 0
    self.close = 0
    self.change = 0
    self.oiDayHigh = 0
    self.oiDayLow = 0
    self.lowerCiruitLimit = 0
    self.upperCircuitLimit = 0
  
  @staticmethod
  def get_quote(broker_handle, tradingsymbol, isFnO = False):
    broker = "zerodha"
    
    logging.debug(f"Broker Handle {broker_handle}")
    if broker == "zerodha":
      key = ('NFO:' + tradingsymbol) if isFnO == True else ('NSE:' + tradingsymbol)
      bQuoteResp = broker_handle.quote(key) 
      bQuote = bQuoteResp[key]
      # convert broker quote to our system quote
      quote = Quotes(tradingsymbol)
      quote.tradingsymbol = tradingsymbol
      quote.lastTradedPrice = bQuote['last_price']
      quote.lastTradedQuantity = bQuote['last_quantity']
      quote.avgTradedPrice = bQuote['average_price']
      quote.volume = bQuote['volume']
      quote.totalBuyQuantity = bQuote['buy_quantity']
      quote.totalSellQuantity = bQuote['sell_quantity']
      ohlc = bQuote['ohlc']
      quote.open = ohlc['open']
      quote.high = ohlc['high']
      quote.low = ohlc['low']
      quote.close = ohlc['close']
      quote.change = bQuote['net_change']
      quote.oiDayHigh = bQuote['oi_day_high']
      quote.oiDayLow = bQuote['oi_day_low']
      quote.lowerCiruitLimit = bQuote['lower_circuit_limit']
      quote.upperCircuitLimit = bQuote['upper_circuit_limit']
    else:
      # The logic may be different for other brokers
      quote = None
    return quote

  @staticmethod
  def getCMP(broker_handle, tradingsymbol, isFnO):
    quote = Quotes.get_quote(broker_handle, tradingsymbol, isFnO)
    if quote:
      return quote.lastTradedPrice
    else:
      return 0