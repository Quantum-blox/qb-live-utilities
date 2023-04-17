from vqt_utils.constants.OrderCategory import OrderCategory
from vqt_utils.model.db_connector import DBConnector
from vqt_utils.logger.logger import logging

class Order:
    def __init__(self, orderInputParams=None):
        self.tradingsymbol = orderInputParams.tradingsymbol if orderInputParams != None else ""
        self.exchange = orderInputParams.exchange if orderInputParams != None else "NSE"
        self.product_type = orderInputParams.product_type if orderInputParams != None else ""
        # LIMIT/MARKET/SL-LIMIT/SL-MARKET
        self.order_type = orderInputParams.order_type if orderInputParams != None else ""
        self.price = orderInputParams.price if orderInputParams != None else 0
        # Applicable in case of SL orders
        self.trigger_price = orderInputParams.trigger_price if orderInputParams != None else 0
        self.quantity = orderInputParams.qty if orderInputParams != None else 0
        self.order_id = None  # The order id received from broker after placing the order
        self.order_status = 'CREATED'  # One of the status defined in ordermgmt.order_status
        self.average_price = 0  # Average price at which the order is filled
        self.filled_quantity = 0  # Filled quantity
        self.pending_quantity = 0  # Qty - Filled quantity
        self.order_place_timestamp = None  # Timestamp when the order is placed
        # Applicable if you modify the order Ex: Trailing SL
        self.last_order_update_timestamp = None
        # In case any order rejection or any other error save the response from broker in this field
        self.message = None
        # this will help us differentiate if an order is entry/sl order
        self.is_entry_order = False  # orderInputParams.is_entry_order
        self.user_id = None
        self.trade_id = None
        self.category = None
        self.exchange_order_id = None
        self.instrument_token = None
        self.tag = None
        self.is_live = True
        self.transaction_type = None #BUY/SELL

    def save(self):
        try:
            query = """ INSERT INTO live_orders(
                    order_id, category, trade_id, 
                    user_id, tradingsymbol, exchange,
                    product_type, order_type, price, 
                    trigger_price, quantity, order_status,
                    average_price, filled_quantity, 
                    pending_quantity, order_place_timestamp, 
                    last_order_update_timestamp, message, 
                    exchange_order_id, instrument_token,
                    tag
                )
                VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT(order_id)
                DO
                UPDATE SET order_id = EXCLUDED.order_id,
                    category = EXCLUDED.category,
                    trade_id = EXCLUDED.trade_id,
                    user_id = EXCLUDED.user_id,
                    tradingsymbol = EXCLUDED.tradingsymbol,
                    exchange = EXCLUDED.exchange,
                    product_type = EXCLUDED.product_type,
                    order_type = EXCLUDED.order_type,
                    price = EXCLUDED.price,
                    trigger_price = EXCLUDED.trigger_price,
                    quantity = EXCLUDED.quantity,
                    order_status = EXCLUDED.order_status,
                    average_price = EXCLUDED.average_price,
                    filled_quantity = EXCLUDED.filled_quantity,
                    pending_quantity = EXCLUDED.pending_quantity,
                    order_place_timestamp = EXCLUDED.order_place_timestamp,
                    last_order_update_timestamp = EXCLUDED.last_order_update_timestamp,
                    message = EXCLUDED.message,
                    exchange_order_id = EXCLUDED.exchange_order_id,
                    instrument_token = EXCLUDED.instrument_token,
                    tag = EXCLUDED.tag
                """
            data = (
                self.order_id, self.category, self.trade_id,
                self.user_id, self.tradingsymbol, self.exchange,
                self.product_type, self.order_type, self.price,
                self.trigger_price, self.quantity, self.order_status,
                self.average_price, self.filled_quantity,
                self.pending_quantity, str(self.order_place_timestamp),
                str(self.last_order_update_timestamp), self.message,
                self.exchange_order_id, self.instrument_token,
                self.tag,
            )
            DBConnector.execute_query(query, data)
            return True
        except Exception as e:
            logging.exception(e)
            return False

    @staticmethod
    def get_order_by_id(order_id):
        query = """SELECT * FROM orders WHERE order_id = %s"""
        param = (order_id,)
        fields = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = False
        order.load_from_dict(fields)
        return order
    
    @staticmethod
    def get_live_order_by_id(order_id):
        query = """SELECT * FROM live_orders WHERE order_id = %s"""
        param = (order_id,)
        fields = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = True
        order.load_from_dict(fields)
        return order

    def load_from_dict(self, fields):
        if fields == None:
            return
        for key in fields:
            setattr(self, key, fields[key])

    @staticmethod
    def get_entry_order_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM orders WHERE trade_id = %s and user_id = %s and category = %s"""
        param = (trade_id, user_id, OrderCategory.ENTRY_ORDER)
        record = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = False
        order.load_from_dict(record)
        return order

    @staticmethod
    def get_orders_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM orders WHERE trade_id = %s and user_id = %s"""
        param = (trade_id, user_id)
        records = DBConnector.fetchall(query, param)
        entry_order = sl_order = None
        entry_order.is_live = False
        sl_order.is_live = False
        for record in records:
            if record['category'] == OrderCategory.ENTRY_ORDER:
                entry_order = Order()
                entry_order.load_from_dict(record)
            elif record['category'] == OrderCategory.SL_ORDER:
                sl_order = Order()
                sl_order.load_from_dict(record)

        return entry_order, sl_order

    @staticmethod
    def get_all_live_orders(user_id):
        query = """SELECT * FROM live_orders WHERE user_id = %s"""
        param = (user_id,)
        records = DBConnector.fetchall(query, param)
        orders = []
        for record in records:
            order = Order()
            order.load_from_dict(record)
            orders.append(order)
        return orders
    
    @staticmethod
    def get_sl_order_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM orders WHERE trade_id = %s and user_id = %s and category = %s"""
        param = (trade_id, user_id, OrderCategory.SL_ORDER)
        record = DBConnector.fetchone(query, param)
        order = Order()
        order.load_from_dict(record)
        return order

    @staticmethod
    def get_live_order_by_id(order_id, user_id):
        query = """SELECT * FROM live_orders WHERE order_id = %s and user_id = %s"""
        param = (order_id, user_id)
        fields = DBConnector.fetchone(query, param)
        order = Order()
        order.load_from_dict(fields)
        return order

    @staticmethod
    def get_live_entry_order_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM live_orders WHERE trade_id = %s and user_id = %s and category = %s"""
        param = (trade_id, user_id, OrderCategory.ENTRY_ORDER)
        record = DBConnector.fetchone(query, param)
        order = Order()
        order.load_from_dict(record)
        return order

    @staticmethod
    def get_live_orders_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM live_orders WHERE trade_id = %s and user_id = %s"""
        param = (trade_id, user_id)
        records = DBConnector.fetchall(query, param)
        entry_order = sl_order = None
        for record in records:
            if record['category'] == OrderCategory.ENTRY_ORDER:
                entry_order = Order()
                entry_order.load_from_dict(record)
            elif record['category'] == OrderCategory.SL_ORDER:
                sl_order = Order()
                sl_order.load_from_dict(record)

        return entry_order, sl_order

    @staticmethod
    def get_live_sl_order_by_trade_id(trade_id, user_id):
        query = """SELECT * FROM live_orders WHERE trade_id = %s and user_id = %s and category = %s"""
        param = (trade_id, user_id, OrderCategory.SL_ORDER)
        record = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = True
        order.load_from_dict(record)
        return order


    def update_live_order_status(self, status):
        self.order_status = status
        query = 'UPDATE live_orders SET order_status = %s WHERE order_id = %s'
        param = (status, self.order_id)
        DBConnector.execute_query(query, param)

    def update_attr(self, attr_key, attr_value):
        try:
            query = "UPDATE live_orders SET "+attr_key+"=%s where order_id = %s"
            param = (attr_value, self.order_id)
            DBConnector.execute_query(query, param)
            setattr(self, attr_key, attr_value)
            return True

        except Exception as e:
            logging.exception(e)
            return False

    @staticmethod
    def move_live_orders_to_order():
        move_query = """
            INSERT INTO orders (
                order_id, category, trade_id,  user_id, tradingsymbol, exchange,
                product_type, order_type, price, trigger_price, quantity, 
                order_status, average_price, filled_quantity, pending_quantity, 
                order_place_timestamp, last_order_update_timestamp, message, 
                exchange_order_id, instrument_token, tag
            )  SELECT (
                order_id, category::varchar::enum_orders_category, trade_id,  user_id, tradingsymbol, exchange,
                product_type, order_type, price, trigger_price, quantity, 
                order_status, average_price, filled_quantity, pending_quantity, 
                order_place_timestamp, last_order_update_timestamp, message, 
                exchange_order_id, instrument_token, tag
            )
            FROM live_orders
            ON CONFLICT(order_id)
            DO
            UPDATE SET order_id = EXCLUDED.order_id,
                category = EXCLUDED.category::varchar::enum_orders_category,
                trade_id = EXCLUDED.trade_id,
                user_id = EXCLUDED.user_id,
                tradingsymbol = EXCLUDED.tradingsymbol,
                exchange = EXCLUDED.exchange,
                product_type = EXCLUDED.product_type,
                order_type = EXCLUDED.order_type,
                price = EXCLUDED.price,
                trigger_price = EXCLUDED.trigger_price,
                quantity = EXCLUDED.quantity,
                order_status = EXCLUDED.order_status,
                average_price = EXCLUDED.average_price,
                filled_quantity = EXCLUDED.filled_quantity,
                pending_quantity = EXCLUDED.pending_quantity,
                order_place_timestamp = EXCLUDED.order_place_timestamp,
                last_order_update_timestamp = EXCLUDED.last_order_update_timestamp,
                message = EXCLUDED.message,
                exchange_order_id = EXCLUDED.exchange_order_id,
                instrument_token = EXCLUDED.instrument_token,
                tag = EXCLUDED.tag
        """
        DBConnector.execute_query(move_query)

        delete_query = """DELETE FROM live_orders"""
        DBConnector.execute_query(delete_query)
