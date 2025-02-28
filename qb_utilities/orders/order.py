from qb_utilities.constants.OrderCategory import OrderCategory
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger.logger import logging
from qb_utilities.constants.OrderStatus import OrderStatus
from qb_utilities.constants.OrderType import OrderType
from qb_utilities.constants.Direction import Direction

from qb_utilities.config.config import VisenDatabaseConfig
import json


class Order:
    def __init__(self, orderInputParams=None):
        self.tradingsymbol = (
            orderInputParams.tradingsymbol if orderInputParams != None else ""
        )
        self.exchange = orderInputParams.exchange if orderInputParams != None else "NSE"
        self.product_type = (
            orderInputParams.product_type if orderInputParams != None else ""
        )  #'product'
        # LIMIT/MARKET/SL-LIMIT/SL-MARKET
        self.order_type = (
            orderInputParams.order_type if orderInputParams != None else ""
        )
        self.price = orderInputParams.price if orderInputParams != None else 0
        # Applicable in case of SL orders
        self.trigger_price = (
            orderInputParams.trigger_price if orderInputParams != None else 0
        )
        self.quantity = orderInputParams.qty if orderInputParams != None else 0
        self.order_id = (
            None  # The order id received from broker after placing the order
        )
        self.order_status = (
            OrderStatus.CREATED
        )  # One of the status defined in ordermgmt.order_status #'status'
        self.average_price = 0  # Average price at which the order is filled
        self.filled_quantity = 0  # Filled quantity
        self.pending_quantity = 0  # Qty - Filled quantity
        self.order_place_timestamp = None  # Timestamp when the order is placed #ref_src
        # Applicable if you modify the order Ex: Trailing SL
        self.last_order_update_timestamp = None  # ref_src
        # In case any order rejection or any other error save the response from broker in this field
        self.message = None  #'status_message'
        # this will help us differentiate if an order is entry/sl order
        # self.is_entry_order = orderInputParams.is_entry_order if orderInputParams != None else True #ref_src
        self.user_id = (
            orderInputParams.user_id if orderInputParams != None else None
        )  #'account_id'
        self.trade_id = (
            orderInputParams.trade_id if orderInputParams != None else -1
        )  # ref_src
        # Review: To check if this assigment is right Order.get_all_live_orders()
        self.category = orderInputParams.category if orderInputParams != None else OrderCategory.ENTRY_ORDER
        self.exchange_order_id = None
        self.instrument_token = None
        self.tag = None
        self.is_live = True  # ref_src
        if orderInputParams != None:
            if orderInputParams.direction == Direction.LONG:
                self.transaction_type = "BUY"
            elif orderInputParams.direction == Direction.SHORT:
                self.transaction_type = "SELL"
        self.strategy_id = (
            orderInputParams.strategy_id if orderInputParams != None else -1
        )
        self.quant_id = None

    def save(self):
        try:
            # query = """ INSERT INTO live_orders(
            #         order_id, category, trade_id,
            #         user_id, tradingsymbol, exchange,
            #         product_type, order_type, price,
            #         trigger_price, quantity, order_status,
            #         average_price, filled_quantity,
            #         pending_quantity, order_place_timestamp,
            #         last_order_update_timestamp, message,
            #         exchange_order_id, instrument_token,
            #         tag
            #     )
            #     VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            #     ON CONFLICT(order_id)
            #     DO
            #     UPDATE SET order_id = EXCLUDED.order_id,
            #         category = EXCLUDED.category,
            #         trade_id = EXCLUDED.trade_id,
            #         user_id = EXCLUDED.user_id,
            #         tradingsymbol = EXCLUDED.tradingsymbol,
            #         exchange = EXCLUDED.exchange,
            #         product_type = EXCLUDED.product_type,
            #         order_type = EXCLUDED.order_type,
            #         price = EXCLUDED.price,
            #         trigger_price = EXCLUDED.trigger_price,
            #         quantity = EXCLUDED.quantity,
            #         order_status = EXCLUDED.order_status,
            #         average_price = EXCLUDED.average_price,
            #         filled_quantity = EXCLUDED.filled_quantity,
            #         pending_quantity = EXCLUDED.pending_quantity,
            #         order_place_timestamp = EXCLUDED.order_place_timestamp,
            #         last_order_update_timestamp = EXCLUDED.last_order_update_timestamp,
            #         message = EXCLUDED.message,
            #         exchange_order_id = EXCLUDED.exchange_order_id,
            #         instrument_token = EXCLUDED.instrument_token,
            #         tag = EXCLUDED.tag
            #     """
            # data = (
            #     self.order_id, self.category, self.trade_id,
            #     self.user_id, self.tradingsymbol, self.exchange,
            #     self.product_type, self.order_type, self.price,
            #     self.trigger_price, self.quantity, self.order_status,
            #     self.average_price, self.filled_quantity,
            #     self.pending_quantity, str(self.order_place_timestamp),
            #     str(self.last_order_update_timestamp), self.message,
            #     self.exchange_order_id, self.instrument_token,
            #     self.tag,
            # )
            # DBConnector.execute_query(query, data)

            ########## VISEN-DB ##########
            if self.quant_id == None:
                self.quant_id = Order.get_quantid(self.user_id)
                logging.warning(
                    f"Quant ID taken : {self.quant_id} for user-id {self.user_id}"
                )
                if self.quant_id == None:
                    logging.warning(f"Quant ID NOT found for user-id {self.user_id}")
                    return False

            query = """ SELECT insert_update_liveorder(
                            %s, %s, %s, 
                            %s, %s, %s, %s,
                            %s, %s, %s,
                            %s, %s, %s, 
                            %s, %s,
                            %s, %s, 
                            %s, %s,
                            %s, %s,
                            %s, %s, %s
                            )
                """

            # logging.warning(f"Order Packet Params : {self.order_id}, {self.category}, {self.trade_id},
            #     {self.quant_id}, {self.user_id}, {self.tradingsymbol}, {self.exchange},
            #     {self.product_type}, self.order_type}, {str(self.price)},
            #     {self.trigger_price}, {self.quantity}, {self.order_status},
            #     {self.average_price}, {self.filled_quantity},
            #     {self.pending_quantity}, {str(self.order_place_timestamp)},
            #     {str(self.last_order_update_timestamp)}, {self.message},
            #     {self.exchange_order_id}, {str(self.instrument_token)},
            #     {self.tag}, {self.strategy_id}")

            data = (
                self.order_id,
                self.category,
                self.trade_id,
                self.quant_id,
                self.user_id,
                self.tradingsymbol,
                self.exchange,
                self.product_type,
                self.order_type,
                self.price,
                self.trigger_price,
                self.quantity,
                self.order_status,
                self.average_price,
                self.filled_quantity,
                self.pending_quantity,
                str(self.order_place_timestamp),
                str(self.last_order_update_timestamp),
                self.message,
                self.exchange_order_id,
                str(self.instrument_token),
                self.tag,
                str(self.strategy_id),
                self.transaction_type,
            )
            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            logging.warning(
                f"Live order inserted successfully for order-id{self.order_id}"
            )

            ########## VISEN-DB ##########
            def insert_order_status():
                try:
                    query = """
                        SELECT insert_order_status_history(
                        %s, %s, %s, 
                        %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s, 
                        %s, %s,
                        %s, %s, 
                        %s, %s,
                        %s, %s,
                        %s, %s, %s
                        )
                    """
                    data = (
                        self.order_id, self.category, self.trade_id,
                        self.quant_id, self.user_id, self.tradingsymbol, self.exchange,
                        self.product_type, self.order_type, self.price,
                        self.trigger_price, self.quantity, self.order_status,
                        self.average_price, self.filled_quantity,
                        self.pending_quantity, str(self.order_place_timestamp),
                        str(self.last_order_update_timestamp), self.message,
                        self.exchange_order_id, str(self.instrument_token),
                        self.tag, str(self.strategy_id), self.transaction_type
                    )
                    DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
                    logging.warning(f"Live order status inserted successfully for order-id{self.order_id}")
                    return True
                except Exception as e:
                    logging.exception(e)
                    return False

            # calling insert_order_status after saving the live order
            insert_order_status()

            def insert_order_status():
                try:
                    query = """
                                   SELECT insert_order_status_history(
                                   %s, %s, %s, 
                                   %s, %s, %s, %s,
                                   %s, %s, %s,
                                   %s, %s, %s, 
                                   %s, %s,
                                   %s, %s, 
                                   %s, %s,
                                   %s, %s,
                                   %s, %s, %s
                                   )
                               """
                    data = (
                        self.order_id, self.category, self.trade_id,
                        self.quant_id, self.user_id, self.tradingsymbol, self.exchange,
                        self.product_type, self.order_type, self.price,
                        self.trigger_price, self.quantity, self.order_status,
                        self.average_price, self.filled_quantity,
                        self.pending_quantity, str(self.order_place_timestamp),
                        str(self.last_order_update_timestamp), self.message,
                        self.exchange_order_id, str(self.instrument_token),
                        self.tag, str(self.strategy_id), self.transaction_type
                    )
                    DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
                    logging.warning(f"Live order status inserted successfully for order-id{self.order_id}")
                    return True
                except Exception as e:
                    logging.exception(e)
                    return False

                # calling insert_order_status after saving the live order

            insert_order_status()

            return True
        except Exception as e:
            logging.exception(e)
            return False

    def serialize(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__,
        )

    @staticmethod
    def deserialise(obj_string):
        order = Order()
        order_dict = json.loads(obj_string)
        order.load_from_dict(order_dict)
        return order

    ####### SIMULATION TESING - SHOULD BE REMOVED LATER - BALA ######################
    @staticmethod
    def build_static_orders(strategy_id):
        orders = []
        list_orders = {}
        # "241106200701018"
        list_orders["4"] = [
            {
                "account_id": "RH1313",
                "unfilled_quantity": 0,
                "checksum": "",
                "placed_by": "RH1313",
                "order_id": "241106200701888",
                "exchange_order_id": "1200000060784321",
                "parent_order_id": "NULL",
                "status": "OPEN",
                "status_message": "NULL",
                "status_message_raw": "NULL",
                "order_timestamp": "2024-11-06 10:15:46",
                "exchange_update_timestamp": "2024-11-06 10:15:46",
                "exchange_timestamp": "2024-11-06 10:15:46",
                "variety": "regular",
                "exchange": "NFO",
                "tradingsymbol": "NIFTY24N0724500CE",
                "instrument_token": 12139522,
                "order_type": "LIMIT",
                "transaction_type": "BUY",
                "validity": "DAY",
                "product": "NRML",
                "quantity": 25,
                "disclosed_quantity": 0,
                "price": 1,
                "trigger_price": 0,
                "average_price": 0,
                "filled_quantity": 0,
                "pending_quantity": 25,
                "cancelled_quantity": 0,
                "market_protection": 0,
                "meta": {},
                "tag": "NULL",
                "guid": "106206X8czub2p16oER",
            },
            {
                "account_id": "ZH1892",
                "unfilled_quantity": 0,
                "checksum": "",
                "placed_by": "ZH1892",
                "order_id": "241106200701234",
                "exchange_order_id": "1200000060784322",
                "parent_order_id": "NULL",
                "status": "OPEN",
                "status_message": "NULL",
                "status_message_raw": "NULL",
                "order_timestamp": "2024-11-06 10:15:46",
                "exchange_update_timestamp": "2024-11-06 10:15:46",
                "exchange_timestamp": "2024-11-06 10:15:46",
                "variety": "regular",
                "exchange": "NFO",
                "tradingsymbol": "NIFTY24N0724500CE",
                "instrument_token": 12139266,
                "order_type": "LIMIT",
                "transaction_type": "BUY",
                "validity": "DAY",
                "product": "NRML",
                "quantity": 25,
                "disclosed_quantity": 0,
                "price": 1,
                "trigger_price": 0,
                "average_price": 0,
                "filled_quantity": 0,
                "pending_quantity": 25,
                "cancelled_quantity": 0,
                "market_protection": 0,
                "meta": {},
                "tag": "NULL",
                "guid": "106206X8czub2p16oER",
            },
        ]

        list_orders["3"] = [
            {
                "account_id": "ZH1892",
                "unfilled_quantity": 0,
                "checksum": "",
                "placed_by": "ZH1892",
                "order_id": "241106200701235",
                "exchange_order_id": "1200000060784322",
                "parent_order_id": "NULL",
                "status": "OPEN",
                "status_message": "NULL",
                "status_message_raw": "NULL",
                "order_timestamp": "2024-11-06 10:15:46",
                "exchange_update_timestamp": "2024-11-06 10:15:46",
                "exchange_timestamp": "2024-11-06 10:15:46",
                "variety": "regular",
                "exchange": "NFO",
                "tradingsymbol": "NIFTY24N0724500CE",
                "instrument_token": 12139010,
                "order_type": "LIMIT",
                "transaction_type": "BUY",
                "validity": "DAY",
                "product": "NRML",
                "quantity": 25,
                "disclosed_quantity": 0,
                "price": 1,
                "trigger_price": 0,
                "average_price": 0,
                "filled_quantity": 0,
                "pending_quantity": 25,
                "cancelled_quantity": 0,
                "market_protection": 0,
                "meta": {},
                "tag": "NULL",
                "guid": "106206X8czub2p16oER",
            },
            {
                "account_id": "RH1313",
                "unfilled_quantity": 0,
                "checksum": "",
                "placed_by": "RH1313",
                "order_id": "241106200701019",
                "exchange_order_id": "1200000060784321",
                "parent_order_id": "NULL",
                "status": "OPEN",
                "status_message": "NULL",
                "status_message_raw": "NULL",
                "order_timestamp": "2024-11-06 10:15:46",
                "exchange_update_timestamp": "2024-11-06 10:15:46",
                "exchange_timestamp": "2024-11-06 10:15:46",
                "variety": "regular",
                "exchange": "NFO",
                "tradingsymbol": "NIFTY24N0724500CE",
                "instrument_token": 12139778,
                "order_type": "LIMIT",
                "transaction_type": "BUY",
                "validity": "DAY",
                "product": "NRML",
                "quantity": 25,
                "disclosed_quantity": 0,
                "price": 1,
                "trigger_price": 0,
                "average_price": 0,
                "filled_quantity": 0,
                "pending_quantity": 25,
                "cancelled_quantity": 0,
                "market_protection": 0,
                "meta": {},
                "tag": "NULL",
                "guid": "106206X8czub2p16oER",
            },
            {
                "account_id": "RH1313",
                "unfilled_quantity": 0,
                "checksum": "",
                "placed_by": "RH1313",
                "order_id": "241106200701020",
                "exchange_order_id": "1200000060784321",
                "parent_order_id": "NULL",
                "status": "OPEN",
                "status_message": "NULL",
                "status_message_raw": "NULL",
                "order_timestamp": "2024-11-06 10:15:46",
                "exchange_update_timestamp": "2024-11-06 10:15:46",
                "exchange_timestamp": "2024-11-06 10:15:46",
                "variety": "regular",
                "exchange": "NFO",
                "tradingsymbol": "NIFTY24N0724500CE",
                "instrument_token": 12139778,
                "order_type": "LIMIT",
                "transaction_type": "BUY",
                "validity": "DAY",
                "product": "NRML",
                "quantity": 25,
                "disclosed_quantity": 0,
                "price": 5,
                "trigger_price": 0,
                "average_price": 0,
                "filled_quantity": 0,
                "pending_quantity": 25,
                "cancelled_quantity": 0,
                "market_protection": 0,
                "meta": {},
                "tag": "NULL",
                "guid": "106206X8czub2p16oER",
            },
        ]

        trade_ids = {}
        trade_ids["4"] = "1f34e376-d55e-4dd6-9cbf-354a2b313f88"
        trade_ids["3"] = "1f34e376-d55e-4dd6-9cbf-354a2b313f89"

        if not list_orders.__contains__(strategy_id):
            return orders

        for order in list_orders[strategy_id]:
            ord = Order()
            ord.user_id = order["account_id"]
            ord.instrument_token = order["instrument_token"]
            ord.transaction_type = order["transaction_type"]
            ord.order_status = OrderStatus.OPEN
            ord.trade_id = trade_ids[strategy_id]
            ord.order_id = order["order_id"]
            ord.order_place_timestamp = "123455"
            ord.last_order_update_timestamp = "123456"
            ord.strategy_id = strategy_id
            orders.append(ord)

        # orders[0].save()

        return orders

    ####### SIMULATION TESING - SHOULD BE REMOVED LATER - BALA ######################

    @staticmethod
    def get_live_orders_by_strategy_id(strategy_id):
        query = """select get_liveorders_by_strategy(%s) """
        params = strategy_id
        records = DBConnector.execute_query(query, params, config=VisenDatabaseConfig)
        records = records[0]["get_liveorders_by_strategy"]
        orders = []
        if records:
            for record in records:
                order = Order()
                order.is_live = True
                order.load_from_dict(record)
                # order.instrument_token = int(order.instrument_token)
                order.price = float(order.price) if order.price else 0
                orders.append(order)

        return orders

    @staticmethod
    def get_quantid(client_id):
        """
        Retrieves quant ID based on client ID.

        Args:
            client_id (str): The client ID.

        Returns:
            quant_id (str)
        """
        try:
            # Query with placeholders for security
            query = """select get_quantid_by_name(%s)"""
            params = (str(client_id),)  # Pass parameters in a tuple
            # Fetch results from the database
            records = DBConnector.execute_query(
                query, params, config=VisenDatabaseConfig
            )
            if records:
                return records[0]["get_quantid_by_name"]["quantid"]
            else:
                raise ValueError(
                    "No data returned for the given strategy_name and client_id."
                )

            return None

        except Exception as e:
            print(f"Error while fetching strategy and quant IDs: {e}")
            return None

    @staticmethod
    def get_order_by_id(order_id, user_id):
        query = """SELECT * FROM orders WHERE order_id = %s and user_id = %s"""
        param = (order_id, user_id)
        fields = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = False
        order.load_from_dict(fields)
        return order

    @staticmethod
    def get_all_live_orders():
        query = """SELECT get_liveorders()"""
        records = DBConnector.execute_query(query, config=VisenDatabaseConfig)
        records = records[0]["get_liveorders"]
        orders = []
        for record in records:
            order = Order()
            order.load_from_dict(record)
            orders.append(order)
        return orders

    @staticmethod
    def get_live_order_by_id(order_id, user_id):
        query = """SELECT * FROM live_orders WHERE order_id = %s and user_id = %s"""
        param = (order_id, user_id)
        fields = DBConnector.fetchone(query, param)
        order = Order()
        order.is_live = True
        order.load_from_dict(fields)
        return order

    def load_from_dict(self, fields, old_order=None):
        if fields == None:
            return
        for key in fields:
            if key == "status":
                setattr(self, "order_status", fields[key])
            elif key == "account_id":
                setattr(self, "user_id", fields[key])
            elif key == "product":
                setattr(self, "product_type", fields[key])
            elif key == "status_message":
                setattr(self, "message", fields[key])
            else:
                setattr(self, key, fields[key])

        if old_order != None:
            self.category = old_order.category
            self.order_place_timestamp = old_order.order_place_timestamp
            self.last_order_update_timestamp = old_order.last_order_update_timestamp
            self.trade_id = old_order.trade_id
            self.is_live = old_order.is_live
            self.strategy_id = old_order.strategy_id
            self.quant_id = old_order.quant_id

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
            if record["category"] == OrderCategory.ENTRY_ORDER:
                entry_order = Order()
                entry_order.load_from_dict(record)
            elif record["category"] == OrderCategory.SL_ORDER:
                sl_order = Order()
                sl_order.load_from_dict(record)

        return entry_order, sl_order

    @staticmethod
    def get_all_live_orders_1(user_id):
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
            if record["category"] == OrderCategory.ENTRY_ORDER:
                entry_order = Order()
                entry_order.load_from_dict(record)
            elif record["category"] == OrderCategory.SL_ORDER:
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
        query = "UPDATE live_orders SET order_status = %s WHERE order_id = %s"
        param = (status, self.order_id)
        DBConnector.execute_query(query, param)

    def update_attr(self, attr_key, attr_value):
        try:
            query = "UPDATE live_orders SET " + attr_key + "=%s where order_id = %s"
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


# Order.build_static_orders('4')

# Order.get_all_live_orders()
