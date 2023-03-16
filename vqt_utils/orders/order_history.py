from vqt_utils.model.db_connector import DBConnector
from vqt_utils.logger.logger import logging

class OrderHistory:
    """ This class is used to maintain Order Logs 
    """
    def __init__(self):
        self.account_id = None
        self.unfilled_quantity = None
        self.checksum = None
        self.placed_by = None
        self.status = None
        self.status_message = None
        self.status_message_raw = None
        self.order_timestamp = None
        self.exchange_update_timestamp = None
        self.exchange_timestamp = None
        self.variety = None
        self.exchange = None
        self.tradingsymbol = None
        self.instrument_token = None
        self.order_type = None
        self.transaction_type = None
        self.validity = None
        self.product = None
        self.quantity = None
        self.disclosed_quantity = None
        self.price = None
        self.trigger_price = None
        self.average_price = None
        self.filled_quantity = None
        self.pending_quantity = None
        self.cancelled_quantity = None
        self.market_protection = None
        self.meta = None
        self.tag = None
        self.tags = None
        self.guid = None

    @staticmethod
    def push_order_history_to_db(order_history: 'dict'):
        try:
            query = """ INSERT INTO order_history (
                account_id,unfilled_quantity,checksum,placed_by,order_id,exchange_order_id,
                parent_order_id,status,status_message,status_message_raw,order_timestamp,
                exchange_update_timestamp,exchange_timestamp,variety,exchange,tradingsymbol,
                instrument_token,order_type,transaction_type,validity,product,quantity,
                disclosed_quantity,price,trigger_price,average_price,filled_quantity,
                pending_quantity,cancelled_quantity,market_protection,meta,tag,tags,guid
            ) values (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )"""

            param = (
                order_history['account_id'], order_history['unfilled_quantity'], order_history['checksum'],
                order_history['placed_by'], order_history['order_id'], order_history['exchange_order_id'],
                order_history['parent_order_id'], order_history['status'], order_history['status_message'],
                order_history['status_message_raw'],
                str(order_history['order_timestamp']),
                str(order_history['exchange_update_timestamp']),
                str(order_history['exchange_timestamp']),
                order_history['variety'], order_history['exchange'], order_history['tradingsymbol'],
                order_history['instrument_token'], order_history['order_type'],
                order_history['transaction_type'], order_history['validity'],
                order_history['product'], order_history['quantity'],
                order_history['disclosed_quantity'], order_history['price'],
                order_history['trigger_price'], order_history['average_price'],
                order_history['filled_quantity'], order_history['pending_quantity'],
                order_history['cancelled_quantity'], order_history['market_protection'],
                str(order_history['meta']), order_history['tag'],
                str(order_history['tags']), order_history['guid'],
            )

            DBConnector.execute_query(query, param)

        except Exception as err:
            logging.exception(err)
