from qb_utilities.constants.OrderCategory import OrderCategory
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger.logger import logging
from qb_utilities.constants.OrderStatus import OrderStatus
from qb_utilities.constants.OrderType import OrderType
from qb_utilities.constants.Direction import Direction
from qb_utilities.instruments.broker_instruments_parser import BrokerInstrumentsParser

from qb_utilities.config.config import VisenDatabaseConfig
import json

DEBUG = False


class Order:
    def __init__(self, orderInputParams=None):
        self.tradingsymbol = (
            orderInputParams.tradingsymbol if orderInputParams != None else ""
        )
        self.exchange = orderInputParams.exchange if orderInputParams != None else "NSE"
        self.product_type = (
            orderInputParams.product_type if orderInputParams != None else ""
        )  # 'product'
        # LIMIT/MARKET/SL-LIMIT/SL-MARKET
        self.order_type = (
            orderInputParams.order_type if orderInputParams != None else ""
        )
        self.price = orderInputParams.price if orderInputParams != None else 0
        # Applicable in case of SL orders
        self.trigger_price = (
            orderInputParams.trigger_price if orderInputParams != None else 0
        )
        self.isFnO = orderInputParams.isFnO if orderInputParams != None else False
        self.strike_price = orderInputParams.strike_price if orderInputParams != None else 0    
        self.expiry = orderInputParams.expiry.split("T")[0] if orderInputParams != None else ""
        self.instrument = orderInputParams.instrument if orderInputParams != None else ""

        #self.quantity = orderInputParams.qty if orderInputParams != None else 0
        self.wait_for_limit = orderInputParams.wait_for_limit if orderInputParams != None else False
        self.best_fill = orderInputParams.best_fill if orderInputParams != None else False
    
        self.quantity = (getattr(orderInputParams, "qty", None) or getattr(orderInputParams, "quantity", 0) if orderInputParams else 0)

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
        self.message = None  # 'status_message'
        # this will help us differentiate if an order is entry/sl order
        # self.is_entry_order = orderInputParams.is_entry_order if orderInputParams != None else True #ref_src
        self.user_id = (
            orderInputParams.user_id if orderInputParams != None else None
        )  # 'account_id'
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
        if self.isFnO:
            self.oms_instrument_token,self.oms_tradingsymbol = BrokerInstrumentsParser.get_symbol_instrument_token('zerodha',self.instrument,'NFO-OPT',self.expiry,self.strike_price)
        self.quant_id = None

    @classmethod
    def from_dict(cls, data: dict):
        """Restore Order object from a dict (like broker/Redis payload)"""
        obj = cls()   # bypasses orderInputParams logic
        obj.__dict__.update(data)   # directly load dict into object
        return obj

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
            if not self.quant_id:
                self.quant_id = Order.get_quantid(self.user_id)
                logging.warning(
                    f"Quant ID taken : {self.quant_id} for user-id {self.user_id}"
                )
                if not self.quant_id:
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
                            %s, %s, %s,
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
                self.wait_for_limit,
                self.best_fill,
                self.oms_instrument_token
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
                                   %s, %s, %s,
                                   %s, %s,%s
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
                        self.tag, str(self.strategy_id), self.transaction_type,
                        self.wait_for_limit, self.best_fill,self.oms_instrument_token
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

        '''
        Deserializes a JSON string into an Order object
        '''
        if not obj_string:
            print(f"Warning: Invalid parameters - obj_string={obj_string}")
            return None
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

        """
        Fetches the order by strategy_id
        """
        if not strategy_id:
            print(f"Warning: In get_live_orders_by_strategy_id - Invalid parameters - strategy_id={strategy_id}")
            return None
        try:
            query = """select get_liveorders_by_strategy(%s) """
            params = strategy_id
            records = DBConnector.execute_query(query, params, config=VisenDatabaseConfig)
            if not records or records["get_liveorders_by_strategy"] is None:
                print(f"Warning: In get_live_orders_by_strategy_id - No order found for strategy_id={strategy_id}")
                return None
            records = records[0]["get_liveorders_by_strategy"]
            if DEBUG:
                print("In get_live_orders_by_strategy_id output:", records)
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
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_live_orders_by_strategy_id - {ex}")

    @staticmethod
    def get_quantid(client_id):
        """
        Retrieves quant ID based on client ID.

        Args:
            client_id (str): The client ID.

        Returns:
            quant_id (str)
        """
        if not client_id:
            print(f"Warning: Invalid parameters - client_id={client_id}")
            return None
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

        """
        Fetches an order by order ID and user ID from the database
        """
        if not order_id or not user_id:
            print(f"Warning: In get_order_by_id - Invalid parameters - order_id={order_id}, user_id={user_id}")
            return None
        try:

            query = """SELECT get_order_by_id(%s,%s)"""

            param = (order_id, user_id)
            fields = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not fields or fields["get_order_by_id"] is None:
                print(f"Warning: In get_order_by_id - No order found for order_id={order_id}, user_id={user_id}")
                return None
            fields = fields["get_order_by_id"][0]
            if DEBUG:
                print("In get_order_by_id output:", fields)

            order = Order()
            order.is_live = True
            order.load_from_dict(fields)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_order_by_id - {ex}")

    @staticmethod
    def get_all_live_orders():

        """
        Fetches all the live orders from the database
        """
        try:
            query = """SELECT get_liveorders()"""
            records = DBConnector.execute_query(query, config=VisenDatabaseConfig)
            if not records or not records[0].get("get_liveorders"):
                print(f"Warning: In get_all_live_orders - No order found")
                return None
            records = records[0]["get_liveorders"]
            if DEBUG:
                print("In get_all_live_orders output:", records)
            orders = []
            for record in records:
                order = Order()
                order.load_from_dict(record)
                orders.append(order)
            return orders
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_all_live_orders - {ex}")

    @staticmethod
    def get_live_order_by_id(order_id, user_id):

        """
        Fetches an live order by order ID and user ID from the database
        """
        if not order_id or not user_id:
            print(f"Warning: In get_live_order_by_id - Invalid parameters - order_id={order_id}, user_id={user_id}")
            return None
        try:
            query = """select get_order_by_id(%s,%s)"""
            param = (order_id, user_id)
            fields = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not fields or fields["get_order_by_id"] is None:
                print(f"Warning: In get_live_order_by_id - No order found for order_id={order_id}, user_id={user_id}")
                return None
            fields = fields["get_order_by_id"][0]
            if DEBUG:
                print("In get_live_order_by_id output:", fields)

            order = Order()
            order.is_live = True
            order.load_from_dict(fields)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_live_order_by_id - {ex}")

    # def load_from_dict(self, fields, old_order=None):

    #     """
    #     Sets the object's attributes based on the provided dictionary of field values.
    #     """
       
    #     if not fields:
    #         print(f"Warning: Invalid parameters - fields={fields}")
    #         return None
    #     for key in fields:
    #         if key == "status":
    #             setattr(self, "order_status", fields[key])
    #         elif key == "account_id":
    #             setattr(self, "user_id", fields[key])
    #         elif key == "product":
    #             setattr(self, "product_type", fields[key])
    #         elif key == "status_message":
    #             setattr(self, "message", fields[key])
    #         else:
    #             setattr(self, key, fields[key])


    #     if old_order != None:
    #         self.category = old_order.category
    #         self.order_place_timestamp = old_order.order_place_timestamp
    #         self.last_order_update_timestamp = old_order.last_order_update_timestamp
    #         self.trade_id = old_order.trade_id
    #         self.is_live = old_order.is_live
    #         self.strategy_id = old_order.strategy_id
    #         self.quant_id = old_order.quant_id

    def load_from_dict(self, fields, old_order=None):

        """
        Sets the object's attributes based on the provided dictionary of field values.
        """
       
        if not fields:
            print(f"Warning: Invalid parameters - fields={fields}")
            return None
        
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
        
        key_map = {
                # Common order identifiers
                "order_id": ["order_id", "AppOrderID"],
                "exchange_order_id": ["exchange_order_id", "ExchangeOrderID"],
                "user_id": ["account_id", "LoginID", "ClientID"],
                "tradingsymbol": ["tradingsymbol", "TradingSymbol"],
                "exchange": ["exchange", "ExchangeSegment"],
                "product_type": ["product", "ProductType"],
                "order_type": ["order_type", "OrderType"],
                "price": ["price", "OrderPrice"],
                "quantity": ["quantity", "OrderQuantity"],
                "trigger_price": ["trigger_price", "OrderStopPrice"],
                "transaction_type": ["transaction_type", "OrderSide"],
                "order_status": ["status", "OrderStatus"],
                "average_price": ["average_price", "OrderAverageTradedPrice"],
                "instrument_token": ["instrument_token", "ExchangeInstrumentID"],
                "message": ["status_message", "CancelRejectReason"],
                "tag": ["tag", "OrderUniqueIdentifier"],
            }
       
        # Assign mapped values if available
        for attr, possible_keys in key_map.items():
            for key in possible_keys:
                if key in fields and fields[key] not in (None, "", "NaN"):
                    setattr(self, attr, fields[key])
                    break

        # Preserve attributes from previous order object
        if old_order:
            self.category = old_order.category
            self.order_place_timestamp = old_order.order_place_timestamp
            self.last_order_update_timestamp = old_order.last_order_update_timestamp
            self.trade_id = old_order.trade_id
            self.is_live = old_order.is_live
            self.strategy_id = old_order.strategy_id
            self.quant_id = old_order.quant_id   
            self.oms_instrument_token = old_order.oms_instrument_token

    @staticmethod
    def get_entry_order_by_trade_id(trade_id, user_id):

        """
        Fetches an entry order by trade ID and user ID from the database
        """

        if not trade_id or not user_id:
            print(
                f"Warning: In get_entry_order_by_trade_id - Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """SELECT get_orders_by_tradeid_category(%s,%s,%s)"""
            param = (trade_id, user_id, OrderCategory.ENTRY_ORDER)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_orders_by_tradeid_category"] is None:
                print(
                    f"Warning: In get_entry_order_by_trade_id - No record found in order for trade_id={trade_id}, user_id={user_id} ")
                return None
            record = record["get_orders_by_tradeid_category"][0]
            if DEBUG:
                print("In get_entry_order_by_trade_id output:", record)
            order = Order()
            order.is_live = False
            order.load_from_dict(record)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_entry_order_by_trade_id - {ex}")

    @staticmethod
    def get_orders_by_trade_id(trade_id, user_id):

        '''Fetches the order by trade ID and user ID from the database'''
        if not trade_id or not user_id:
            print(f"Warning: In get_orders_by_trade_id - Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """SELECT get_orders_by_tradeid(%s,%s)"""
            param = (trade_id, user_id)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records or records["get_orders_by_tradeid"] is None:
                print(
                    f"Warning: In get_orders_by_trade_id - No record found in order for trade_id={trade_id}, user_id={user_id} ")
                return None
            records = records[0]["get_orders_by_tradeid"]
            if DEBUG:
                print("In get_orders_by_trade_id output:", records)
            entry_order = sl_order = None
            for record in records:
                if record["category"] == OrderCategory.ENTRY_ORDER:
                    entry_order = Order()
                    entry_order.is_live = False
                    entry_order.load_from_dict(record)
                elif record["category"] == OrderCategory.SL_ORDER:
                    sl_order = Order()
                    sl_order.is_live = False
                    sl_order.load_from_dict(record)

            return entry_order, sl_order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_orders_by_trade_id - {ex}")

    @staticmethod
    def get_all_live_orders_1(user_id):

        '''Fetches the all live order by user ID from the database'''
        if not user_id:
            print(f"Warning: In get_all_live_orders_1 - Invalid parameter - user_id={user_id}")
            return None
        try:
            query = """select get_liveorders_by_clientid(%s)"""
            param = (user_id,)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records or records["get_liveorders_by_clientid"] is None:
                print(f"Warning: In get_all_live_orders_1 - No record found in order for user_id={user_id} ")
                return None
            records = records[0]["get_liveorders_by_clientid"]
            if DEBUG:
                print("In get_all_live_orders_1 output:", records)

            orders = []
            for record in records:
                order = Order()
                order.load_from_dict(record)
                orders.append(order)
            return orders
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_all_live_orders_1 - {ex}")

    @staticmethod
    def get_sl_order_by_trade_id(trade_id, user_id):

        """
        Fetches the order by trade_id, user_id and sell order
        """
        if not trade_id or not user_id:
            print(f"Warning: Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """SELECT get_orders_by_tradeid_category(%s,%s,%s)"""
            param = (trade_id, user_id, OrderCategory.SL_ORDER)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_orders_by_tradeid_category"] is None:
                print(
                    f"Warning: In get_sl_order_by_trade_id -No record found in order for trade_id={trade_id}, user_id={user_id} in sell order")
                return None
            record = record[0]["get_orders_by_tradeid_category"]
            if DEBUG:
                print("In get_sl_order_by_trade_id output:", record)

            order = Order()
            order.load_from_dict(record)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_sl_order_by_trade_id - {ex}")

    @staticmethod
    def get_live_entry_order_by_trade_id(trade_id, user_id):

        """
        Fetches the order by trade_id, user_id and entry order
        """
        if not trade_id or not user_id:
            print(
                f"Warning: In get_live_entry_order_by_trade_id - Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """select get_orders_by_tradeid_category(%s,%s,%s)"""
            param = (trade_id, user_id, OrderCategory.ENTRY_ORDER)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_orders_by_tradeid_category"] is None:
                print(
                    f"Warning: In get_live_entry_order_by_trade_id - No record found in order for trade_id={trade_id}, user_id={user_id} in entry order")
                return None
            record = record["get_orders_by_tradeid_category"][0]
            if DEBUG:
                print("In get_live_entry_order_by_trade_id output:", record)

            order = Order()
            order.load_from_dict(record)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_live_entry_order_by_trade_id - {ex}")

    @staticmethod
    def get_live_orders_by_trade_id(trade_id, user_id):

        """
        Fetches the live order by trade_id, user_id
        """
        if not trade_id or not user_id:
            print(
                f"Warning: In get_live_orders_by_trade_id -Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """select get_orders_by_tradeid(%s, %s)"""
            param = (trade_id, user_id)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records or records["get_orders_by_tradeid"] is None:
                print(
                    f"Warning: In get_live_orders_by_trade_id - No record found in order for trade_id={trade_id}, user_id={user_id} in entry order")
                return None
            records = records[0]["get_orders_by_tradeid"]
            if DEBUG:
                print("In get_live_orders_by_trade_id output:", records)
            entry_order = sl_order = None
            for record in records:
                if record["category"] == OrderCategory.ENTRY_ORDER:
                    entry_order = Order()
                    entry_order.load_from_dict(record)
                elif record["category"] == OrderCategory.SL_ORDER:
                    sl_order = Order()
                    sl_order.load_from_dict(record)

            return entry_order, sl_order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_live_orders_by_trade_id - {ex}")

    @staticmethod
    def get_live_sl_order_by_trade_id(trade_id, user_id):

        """
        Fetches the live order by trade_id, user_id
        """
        if not trade_id or not user_id:
            print(
                f"Warning: In get_live_sl_order_by_trade_id - Invalid parameters - trade_id={trade_id}, user_id={user_id}")
            return None
        try:
            query = """select get_orders_by_tradeid_category(%s,%s,%s)"""
            param = (trade_id, user_id, OrderCategory.SL_ORDER)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_orders_by_tradeid_category"] is None:
                print(
                    f"Warning: In get_live_sl_order_by_trade_id - No record found in order for trade_id={trade_id}, user_id={user_id} in entry order")
                return None
            record = record["get_orders_by_tradeid_category"][0]
            if DEBUG:
                print("In get_live_sl_order_by_trade_id output:", record)
            order = Order()
            order.is_live = True
            order.load_from_dict(record)
            return order
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_live_sl_order_by_trade_id - {ex}")

    def update_live_order_status(self, status):

        """
        Updates the status of live order
        """
        if not status:
            print("Warning:In update_live_order_status - Invalid parameters - status={status}")
            return None
        try:
            self.order_status = status
            # query = "UPDATE live_orders SET order_status = %s WHERE order_id = %s"
            query = "SELECT update_order_status(%s, %s)"
            param = (status, self.order_id)
            DBConnector.execute_query(query, param, config=VisenDatabaseConfig)
        except Exception as ex:
            print(f"Exception: Unexpected Error in update_live_order_status - {ex}")

    # SELECT update_order_attribute('status', 'COMPLETE', '241230101085133');
    def update_attr(self, attr_key, attr_value):
        try:
            query = "SELECT update_order_attribute(%s,%s,%s)"
            param = (attr_key, attr_value, self.order_id)
            DBConnector.execute_query(query, param, config=VisenDatabaseConfig)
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