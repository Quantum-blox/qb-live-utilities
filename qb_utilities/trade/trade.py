from qb_utilities.logger import logging
from datetime import datetime
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.constants.TradeState import TradeState
from qb_utilities.constants.ProductType import ProductType
from qb_utilities.constants.OrderType import OrderType
from qb_utilities.utils.utils import Utils
from qb_utilities.orders.order import Order
from qb_utilities.config.config import VisenDatabaseConfig
from qb_utilities.exception_handler.exceptions import SaveException
import pickle

DEBUG = False


class Trade:
    def __init__(self, tradingsymbol=None, product_type=None, is_futures=False, is_options=False):
        self.exchange = "NSE"
        self.trade_id = Utils.generateTradeID()  # Unique ID for each trade
        self.trade_type = None  # Is it needed ?
        self.tradingsymbol = tradingsymbol
        self.trading_token = None
        self.strategy_id = None
        self.direction = ""
        self.product_type = product_type
        self.is_futures = is_futures  # Futures trade
        self.is_options = is_options  # Options trade
        self.option_type = None  # CE/PE. Applicable only if is_options is True
        # True means place the entry order with Market Order Type
        self.is_place_market_order = False
        # Can be strategy specific. Some can square off at 15:00:00 some can at 15:15:00 etc.
        self.intraday_squareoff_timestamp = None
        self.instrument = None
        self.expiry = None
        self.strike_price = None
        self.reference_price = 0  # Requested entry
        self.entry = 0  # Actual entry. This will be different from reference_price if the order placed is Market order
        self.requested_qty = 0  # Requested quantity
        self.filled_qty = 0  # In case partial fill qty is not equal to filled quantity
        self.freeze_qty = 0
        self.entry_order_type = OrderType.LIMIT  # Defines the entry order type

        # TODO 8: Sankar - Need to add in db
        self.name = ""
        self.trigger_percentage = 0
        self.wait_for_limit = True
        self.best_fill = True
        self.has_stoploss = True
        self.has_target = False
        self.is_stoploss_placed = False
        self.is_target_placed = False
        self.execution_type = None

        self.stop_loss_pct = 0  # The percentage of stoploss from entry price
        self.initial_stop_loss = 0  # Initial stop loss
        self.stop_loss = 0  # This is the current stop loss. In case of trailing SL the current stop_loss and initial_stop_loss will be different after some time
        self.sl_order_type = OrderType.SL_LIMIT  # defines sl order type

        self.target = 0  # Target price if applicable
        self.target_order_type = OrderType.SL_LIMIT
        self.cmp = 0  # Last traded price

        self.trade_state = TradeState.CREATED  # state of the trade
        # Set this timestamp to strategy timestamp if you are not sure what to set
        self.timestamp = None
        # Timestamp when the trade is created (Not triggered)
        self.create_timestamp = datetime.now().timestamp()
        # Timestamp when the trade gets triggered and order placed
        self.start_timestamp = None
        self.end_timestamp = None  # Timestamp when the trade ended
        self.pnl = 0  # Profit loss of the trade. If trade is Active this shows the unrealized pnl else realized pnl
        self.pnl_percentage = 0  # Profit Loss in percentage terms
        self.exit = 0  # Exit price of the trade
        self.exit_reason = None  # SL/Target/SquareOff/Any Other

        """
            Following order objects will be never be saved in DB. 
        """
        self.entry_order: Order = None  # Object of Type Order
        self.sl_order: Order = None  # Object of Type Order
        self.target_order: Order = None  # Object of Type Order

    def equals(self, trade):  # compares to trade objects and returns True if equals
        if trade == None:
            return False
        if self.trade_id == trade.trade_id:
            return True
        if self.tradingsymbol != trade.tradingsymbol:
            return False
        if self.strategy_id != trade.strategy_id:
            return False
        if self.direction != trade.direction:
            return False
        if self.product_type != trade.product_type:
            return False
        if self.reference_price != trade.reference_price:
            return False
        if self.qty != trade.qty:
            return False
        if self.timestamp != trade.timestamp:
            return False
        return True

    def save_state(self, filename):
        with open(filename, "wb") as file:
            pickle.dump(self.__dict__, file)

    def restore_state(self, filename):
        with open(filename, "rb") as file:
            saved_state = pickle.load(file)
        self.__dict__.update(saved_state)

    def save(self):
        try:
            # query = """ INSERT INTO live_trades(
            #         trade_id,name,exchange,trade_type,
            #         tradingsymbol,trading_token,strategy_id,
            #         direction,product_type,is_futures,
            #         is_options,option_type,is_place_market_order,
            #         intraday_squareoff_timestamp,reference_price,
            #         entry,requested_qty,filled_qty,
            #         entry_order_type,stop_loss_pct,initial_stop_loss,
            #         stop_loss,sl_order_type,target,
            #         cmp,trade_state,timestamp,create_timestamp,
            #         start_timestamp,end_timestamp,
            #         pnl,pnl_percentage,exit,
            #         exit_reason
            #     )
            #     VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            #     ON CONFLICT(trade_id)
            #     DO
            #     UPDATE SET name = EXCLUDED.name,
            #         exchange = EXCLUDED.exchange,
            #         trade_type = EXCLUDED.trade_type,
            #         tradingsymbol = EXCLUDED.tradingsymbol,
            #         trading_token = EXCLUDED.trading_token,
            #         strategy_id = EXCLUDED.strategy_id,
            #         direction = EXCLUDED.direction,
            #         product_type = EXCLUDED.product_type,
            #         is_futures = EXCLUDED.is_futures,
            #         is_options = EXCLUDED.is_options,
            #         option_type = EXCLUDED.option_type,
            #         is_place_market_order = EXCLUDED.is_place_market_order,
            #         intraday_squareoff_timestamp = EXCLUDED.intraday_squareoff_timestamp,
            #         reference_price = EXCLUDED.reference_price,
            #         entry = EXCLUDED.entry,
            #         requested_qty = EXCLUDED.requested_qty,
            #         filled_qty = EXCLUDED.filled_qty,
            #         entry_order_type = EXCLUDED.entry_order_type,
            #         stop_loss_pct = EXCLUDED.stop_loss_pct,
            #         initial_stop_loss = EXCLUDED.initial_stop_loss,
            #         stop_loss = EXCLUDED.stop_loss,
            #         sl_order_type = EXCLUDED.sl_order_type,
            #         target = EXCLUDED.target,
            #         cmp = EXCLUDED.cmp,
            #         trade_state = EXCLUDED.trade_state,
            #         timestamp = EXCLUDED.timestamp,
            #         create_timestamp = EXCLUDED.create_timestamp,
            #         start_timestamp = EXCLUDED.start_timestamp,
            #         end_timestamp = EXCLUDED.end_timestamp,
            #         pnl = EXCLUDED.pnl,
            #         pnl_percentage = EXCLUDED.pnl_percentage,
            #         exit = EXCLUDED.exit,
            #         exit_reason = EXCLUDED.exit_reason

            #     """
            query = """SELECT insert_update_trade(
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s)"""
            data = (
                str(self.trade_id),
                self.name,
                self.exchange,
                self.trade_type,
                self.tradingsymbol,
                str(self.trading_token),
                str(self.strategy_id),
                self.direction,
                self.product_type,
                self.is_futures,
                self.is_options,
                self.option_type,
                self.instrument,
                self.expiry,
                self.strike_price,
                self.is_place_market_order,
                self.intraday_squareoff_timestamp,
                float(self.reference_price),
                float(self.entry),
                int(self.requested_qty),
                int(self.filled_qty),
                int(self.freeze_qty),
                self.entry_order_type,
                float(self.stop_loss_pct),
                float(self.initial_stop_loss),
                float(self.stop_loss),
                float(self.trigger_percentage),
                self.sl_order_type,
                float(self.target),
                float(self.cmp),
                self.trade_state,
                self.timestamp,
                int(self.create_timestamp),
                str(self.start_timestamp),
                str(self.end_timestamp),
                float(self.pnl),
                float(self.pnl_percentage),
                float(self.exit),
                self.wait_for_limit,
                self.best_fill,
                self.exit_reason,
            )

            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            return True
        except Exception as e:
            raise SaveException(
                f"Failed to save/update the trade with key '{self.trade_id}' to the database"
            ) from e
            logging.exception(e)
            return False

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    @classmethod
    def from_dict(cls, fields):
        trade = cls()
        trade.load_from_dict(fields)
        return trade

    def update_attr(self, attr_key, attr_value):
        try:
            query = "UPDATE live_trades SET " + attr_key + "=%s where trade_id = %s"
            param = (attr_value, self.trade_id)
            DBConnector.execute_query(query, param)
            setattr(self, attr_key, attr_value)
            return True
        except Exception as e:
            logging.exception(e)
            return False

    @staticmethod
    def get_current_day_trade():
        """
        Fetches the trades data
        """
        try:
            query = """SELECT get_current_day_trade()"""
            records = DBConnector.fetchall(query, config=VisenDatabaseConfig)
            records = records[0]["get_current_day_trade"]
            if not records:
                print(
                    "Warning: In get_current_day_trade - No order found in trades table"
                )
                return None
            if DEBUG:
                print("In get_current_day_trade output:", records)
            trades = []

            for record in records:
                trade = Trade()
                trade.load_from_dict(record)
                trades.append(trade)

            return trades
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_current_day_trade - {ex}")

    @staticmethod
    def get_current_day_trade_by_strategy_id(strategy_id):
        """
        Fetches the trades based on strategy_id
        """

        if not strategy_id:
            print(
                f"Warning: In get_current_day_trade_by_strategy_id - Invalid parameters - strategy_id={strategy_id}"
            )
            return None
        try:

            query = """SELECT get_trades_by_strategy(%s)"""
            param = (strategy_id,)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records:
                print(
                    f"Warning: In get_current_day_trade_by_strategy_id - No order found for strategy_id={strategy_id}"
                )
                return None
            records = records[0]["get_trades_by_strategy"]
            if DEBUG:
                print("In get_current_day_trade_by_strategy_id output:", records)
            trades = []
            for record in records:
                trade = Trade()
                trade.load_from_dict(record)
                trades.append(trade)
            return trades

        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_current_day_trade_by_strategy_id - {ex}"
            )

    @staticmethod
    def get_trade_object_from_orderid(order_id):
        """
        Fetches the trade data for order id
        """
        if not order_id:
            print(
                f"Warning: In get_trade_object_from_orderid - Invalid parameters - order_id={order_id}"
            )
            return None
        try:
            query = """SELECT get_trades_by_orderid(%s)"""
            param = (order_id,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_trades_by_orderid"] is None:
                print(
                    f"Warning: In get_trade_object_from_orderid - No order found for order_id={order_id}"
                )
                return None
            record = record["get_trades_by_orderid"][0]
            if DEBUG:
                print("In get_trade_object_from_orderid output:", record)
            if record is not None:
                trade = Trade()
                trade.load_from_dict(record)
                return trade
            else:
                print(f"Warning: No order found for order_id={order_id}")
                return None

        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_trade_object_from_orderid - {ex}"
            )

    @staticmethod
    def get_trade_object_from_trade_id(trade_id):
        """
        Fetches the trade data by trade id
        """
        if not trade_id:
            print(
                f"Warning: In get_trade_object_from_trade_id - Invalid parameters - trade_id={trade_id}"
            )
            return None
        try:
            query = """SELECT get_trades_by_tradeid(%s)"""
            param = (trade_id,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_trades_by_tradeid"] is None:
                print(
                    f"Warning: In get_trade_object_from_trade_id - No order found for trade_id={trade_id}"
                )
                return None
            record = record["get_trades_by_tradeid"][0]
            if DEBUG:
                print("In get_trade_object_from_trade_id output:", record)
            if record is not None:
                trade = Trade()
                trade.load_from_dict(record)
                return trade
            else:
                return None
        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_trade_object_from_trade_id - {ex}"
            )

    @staticmethod
    def get_live_trade_object_from_trade_name(name):
        """
        Fetches the live order from trade data using name
        """
        if not name:
            print(
                f"Warning: In get_live_trade_object_from_trade_name - Invalid parameters - name={name}"
            )
            return None
        try:
            trade = None
            query = """SELECT get_live_trades_by_name(%s)"""
            param = (name,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_live_trades_by_name"] is None:
                print(
                    f"Warning:In  No get_live_trade_object_from_trade_name - live trades found for name={name}"
                )
                return None
            record = record["get_live_trades_by_name"][0]
            if DEBUG:
                print("In get_live_trade_object_from_trade_name output:", record)
            if record is not None:
                trade = Trade()
                trade.load_from_dict(record)
            return trade

        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_live_trade_object_from_trade_name - {ex}"
            )

    # Pending
    @staticmethod
    def get_live_trade_object_from_trade_name_like(like_name):
        """
        Fetches all the data by name
        """
        if not like_name:
            print(
                f"Warning: In get_live_trade_object_from_trade_name_like - Invalid parameters - like_name={like_name}"
            )
            return None
        try:
            trades = []
            # query = """SELECT * FROM live_trades
            #         WHERE name LIKE %s
            #         """
            query = "SELECT search_trades_by_name(%s)"
            param = (like_name,)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records:
                print(
                    f"Warning:In  No get_live_trade_object_from_trade_name_like - live trades found for like_name={like_name}"
                )
                return None
            records = records[0]["search_trades_by_name"]
            if DEBUG:
                print("In get_live_trade_object_from_trade_name_like -> ", records)
            trades = []

            for record in records:
                trade = Trade()
                trade.load_from_dict(record)
                trades.append(trade)

            return trades
        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_live_trade_object_from_trade_name_like - {ex}"
            )

    @staticmethod
    def get_live_trade_object_from_orderid(order_id):
        """
        Fetches the live trades data using order_id
        """
        if not order_id:
            print(
                f"Warning: In get_live_trade_object_from_orderid - Invalid parameters - order_id={order_id}"
            )
            return None
        try:
            query = """SELECT get_trades_by_orderid(%s)"""
            param = (order_id,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_trades_by_orderid"] is None:
                print(
                    f"Warning: In get_live_trade_object_from_orderid - No live trades found for order_id={order_id}"
                )
                return None
            record = record["get_trades_by_orderid"][0]
            if DEBUG:
                print("In get_live_trade_object_from_orderid output:", record)
            if record is not None:
                print("get_live_trade_object_from_orderid -> ", record)
                trade = Trade()
                trade.load_from_dict(record)
                return trade
            else:
                return None
        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_live_trade_object_from_orderid - {ex}"
            )

    @staticmethod
    def get_live_trade_object_from_trade_id(trade_id):
        """
        Fetches the live trade data using trade_id
        """
        if not trade_id:
            print(
                f"Warning: In get_live_trade_object_from_trade_id - Invalid parameters - trade_id={trade_id}"
            )
            return None
        try:
            query = """SELECT get_trades_by_tradeid(%s)"""
            param = (trade_id,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            if not record or record["get_trades_by_tradeid"] is None:
                print(
                    f"Warning: In get_live_trade_object_from_trade_id - No live trades found for trade_id={trade_id}"
                )
                return None
            record = record["get_trades_by_tradeid"][0]
            if DEBUG:
                print("In get_live_trade_object_from_trade_id output:", record)
            if record is not None:
                trade = Trade()
                trade.load_from_dict(record)
                return trade
            else:
                return None
        except Exception as ex:
            print(
                f"Exception: Unexpected Error in get_live_trade_object_from_trade_id - {ex}"
            )

    @staticmethod
    def move_live_trades_to_trade_history():
        move_query = """ INSERT INTO trades (trade_id, exchange, trade_type, tradingsymbol,
            trading_token, strategy_id, direction, product_type, is_futures,
            is_options, option_type, is_place_market_order,
            intraday_squareoff_timestamp, reference_price,entry, requested_qty,
            filled_qty, entry_order_type, stop_loss_pct,initial_stop_loss,stop_loss,
            sl_order_type,target,cmp,trade_state,timestamp,create_timestamp,
            start_timestamp,end_timestamp, pnl,pnl_percentage,exit,exit_reason
        )
        SELECT trade_id, exchange, trade_type, tradingsymbol,
            trading_token, strategy_id, direction, product_type, is_futures,
            is_options, option_type, is_place_market_order,
            intraday_squareoff_timestamp, reference_price,entry, requested_qty,
            filled_qty, entry_order_type, stop_loss_pct,initial_stop_loss,stop_loss,
            sl_order_type,target,cmp,trade_state,timestamp,create_timestamp,
            start_timestamp,end_timestamp, pnl,pnl_percentage,exit,exit_reason
        FROM live_trades

        ON CONFLICT(trade_id)
        DO
        UPDATE SET exchange = EXCLUDED.exchange,
            trade_type = EXCLUDED.trade_type,
            tradingsymbol = EXCLUDED.tradingsymbol,
            trading_token = EXCLUDED.trading_token,
            strategy_id = EXCLUDED.strategy_id,
            direction = EXCLUDED.direction,
            product_type = EXCLUDED.product_type,
            is_futures = EXCLUDED.is_futures,
            is_options = EXCLUDED.is_options,
            option_type = EXCLUDED.option_type,
            is_place_market_order = EXCLUDED.is_place_market_order,
            intraday_squareoff_timestamp = EXCLUDED.intraday_squareoff_timestamp,
            reference_price = EXCLUDED.reference_price,
            entry = EXCLUDED.entry,
            requested_qty = EXCLUDED.requested_qty,
            filled_qty = EXCLUDED.filled_qty,
            entry_order_type = EXCLUDED.entry_order_type,
            stop_loss_pct = EXCLUDED.stop_loss_pct,
            initial_stop_loss = EXCLUDED.initial_stop_loss,
            stop_loss = EXCLUDED.stop_loss,
            sl_order_type = EXCLUDED.sl_order_type,
            target = EXCLUDED.target,
            cmp = EXCLUDED.cmp,
            trade_state = EXCLUDED.trade_state,
            timestamp = EXCLUDED.timestamp,
            create_timestamp = EXCLUDED.create_timestamp,
            start_timestamp = EXCLUDED.start_timestamp,
            end_timestamp = EXCLUDED.end_timestamp,
            pnl = EXCLUDED.pnl,
            pnl_percentage = EXCLUDED.pnl_percentage,
            exit = EXCLUDED.exit,
            exit_reason = EXCLUDED.exit_reason

        """

        DBConnector.execute_query(move_query)

        delete_query = """DELETE FROM live_trades"""
        DBConnector.execute_query(delete_query)

    @staticmethod
    def save_realised_profit(
        trade_id, user_id, profit, trade_status, strategy_id, entry_price, exit_price
    ):
        """
        Save the realised profit (i.e., complete order)
        """
        if (
            not user_id
            or not trade_id
            or not strategy_id
            or not trade_status
            or not entry_price
            or not exit_price
        ):
            print(
                f"Warning: In save_realised_profit - Invalid parameters - trade_id={trade_id}, user_id={user_id}, strategy_id={strategy_id}, entry_price={entry_price}, trade_status={trade_status}, exit_price={exit_price}"
            )
            return None
        try:
            query = "SELECT insert_realised_profit_MTM(%s,%s,%s,%s,%s,%s,%s)"
            data = (
                trade_id,
                user_id,
                profit,
                trade_status,
                strategy_id,
                entry_price,
                exit_price,
            )
            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            if DEBUG:
                print("In save_realised_profit output insert successfully")
            return True

        except Exception as ex:
            print(f"Exception: Unexpected Error in save_realised_profit - {ex}")

    @staticmethod
    def save_total_mtm(user_id, strategy_id, total_mtm):
        """
        Save the total mtm (i.e., complete order)
        """
        if not user_id or not strategy_id:
            print(
                f"Warning: In save_total_mtm - Invalid parameters - user_id={user_id}, strategy_id={strategy_id}, total_mtm={total_mtm}"
            )
            return None
        try:
            query = "SELECT insert_Total_MTM(%s,%s,%s)"
            data = (user_id, strategy_id, total_mtm)
            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            if DEBUG:
                print("In save_total_mtm output insert successfully")

            return True

        except Exception as ex:
            print(f"Exception: Unexpected Error in save_total_mtm - {ex}")

    @staticmethod
    def get_current_realised_profit():
        """
        Fetches the realised profit for today
        """
        try:
            query = """SELECT get_realised_profit_data()"""
            records = DBConnector.fetchall(query, config=VisenDatabaseConfig)
            records = records[0]["get_realised_profit_data"]
            if not records:
                print(
                    "Warning: In get_current_realised_profit - No order found in trades table"
                )
                return None
            if DEBUG:
                print("In get_current_realised_profit output:", records)
            trades = []

            for record in records:
                trade = Trade()
                trade.load_from_dict(record)
                trades.append(trade)
            return trades
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_current_realised_profit - {ex}")
