import logging

from qb_utilities.constants.TradeState import TradeState
from qb_utilities.trade.trade import Trade
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class TradeHandle:

    @staticmethod
    def generate_trade(strategy_id, name, symbol, token, entry,price, entry_order_type, quantity, stoploss_price,
                       stoploss_order_type,
                       trade_type, direction, start_timestamp, end_timestamp, exit_price, is_save=True):

        trade = Trade(tradingsymbol=symbol)
        trade.name = name
        trade.strategy_id = strategy_id
        trade.direction = direction
        trade.trading_token = token
        trade.requested_entry = entry
        trade.entry = price
        trade.requested_qty = quantity
        trade.entry_order_type = entry_order_type
        trade.initial_stop_loss = stoploss_price
        trade.stop_loss = trade.initial_stop_loss
        trade.sl_order_type = stoploss_order_type
        trade.trade_type = trade_type
        trade.trade_state = TradeState.CREATED
        trade.start_timestamp = int(start_timestamp.timestamp())
        trade.end_timestamp = end_timestamp
        trade.exit = exit_price

        logging.info(f"Checking is_save T or F {is_save}")

        # Save the trade to DB
        if is_save:
            trade.save()
            logging.info(f"trade saved successfully {vars(trade)}")
        return trade
