import logging
import json
from qb_utilities.constants.TradeState import TradeState
from qb_utilities.trade.trade import Trade
from qb_utilities.pubsub.publisher import Publisher
from qb_utilities.constants.Msg import Msg
from qb_utilities.constants.Direction import Direction
from qb_utilities.instruments.instruments import Instruments
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class TradeHandle:

    @staticmethod
    def generate_trade(strategy_id, name, symbol,product_type, is_futures, token, entry,price, entry_order_type, quantity, stoploss_price,
                       stoploss_order_type,
                       trade_type, direction, start_timestamp,exit_price, is_save=True):

        trade = Trade(tradingsymbol=symbol, product_type=product_type, is_futures=is_futures)
        trade.name = name
        trade.strategy_id = strategy_id
        trade.direction = direction
        trade.trading_token = token
        trade.reference_price = entry
        trade.entry = price
        trade.requested_qty = quantity
        trade.entry_order_type = entry_order_type
        trade.initial_stop_loss = stoploss_price
        trade.stop_loss = trade.initial_stop_loss
        trade.sl_order_type = stoploss_order_type
        trade.trade_type = trade_type
        trade.trigger_price = TradeHandle.get_trigger_price(direction, stoploss_price, is_futures)
        trade.trade_state = TradeState.CREATED
        trade.start_timestamp = int(start_timestamp.timestamp())
        trade.exit=exit_price

        logging.info(f"Checking is_save T or F {is_save}")

        # # Save the trade to DB
        # if is_save:
        #     trade.save()
        #     logging.info(f"trade saved successfully {vars(trade)}")
        return trade
    
    def get_trigger_price(direction, price, is_futures):
        trigger_price = float(0.0)
        if is_futures:
            trigger_range = 2
        else: 
            trigger_range = 5

        trigger_price = (
            (price + trigger_range)
            if direction == Direction.LONG
            else (price - trigger_range)
        )
        return TradeHandle.get_rounddown_value_of_tick(trigger_price)
    
    def get_rounddown_value_of_tick(price):
        if price <= 15000:
            tick_size = 0.05
        elif price <= 30000:
            tick_size = 0.10
        else:
            tick_size = 0.20

        if price % tick_size == 0:
            return price
        else:
            return (price // tick_size) * tick_size
    
    @staticmethod
    def cancel_trade(strategy_name, trade):
        producer = Publisher.get_producer()
        msg = {
            "strategy_name": strategy_name,
            "msg_type": Msg.CANCEL_TRADE,
            "trade": trade.__dict__,
        }
        logging.info(f"CANCEL_TRADE : {vars(trade)}")
        producer.send(strategy_name, json.dumps(msg))

    @staticmethod
    def publish_trade(strategy_name, trade):
        producer = Publisher.get_producer()
        msg = {
            "strategy_name": strategy_name,
            "msg_type": Msg.NEW_TRADE,
            "trade": trade.__dict__,
        }
        logging.info(f"NEW_TRADE : {vars(trade)}")

        producer.send(strategy_name, json.dumps(msg))

    @staticmethod
    def update_and_publish_stopLoss(strategy_name, trade):
        producer = Publisher.get_producer()
        trade.save()
        logging.info("update_and_publish_stopLoss")
        msg = {
            "strategy_name": strategy_name,
            "msg_type": Msg.UPDATE_STOPLOSS,
            "trade": trade.__dict__,
        }
        producer.send(strategy_name, json.dumps(msg))


