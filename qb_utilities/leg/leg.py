import json
import logging
from datetime import tzinfo
from typing import List
import psycopg2

from qb_utilities.model.db_connector import DBConnector
from qb_utilities.leg.leg_parameters import Target, Trail, StopLoss, WaitAndTrade, MultipleEntry
from qb_utilities.leg.constants import LegStates
from qb_utilities.constants.OptionLegExecutorConstants import ClosestPremiumType
from qb_utilities.constants.OptionLegExecutorConstants import EntryType
from qb_utilities.instruments.instruments import Instruments
from qb_utilities.utils.utils import Utils
from qb_utilities.exception_handler.exceptions import SaveException


class LegIteration:
    def __init__(self):
        self.key = None
        self.strategy_id = None
        self.iteration = None
        self.strike_symbol = None
        self.strike_token = None
        self.lots = None
        self.premium = None
        self.direction = None
        self.state = None

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    def save(self):
        try:
            query = """ INSERT INTO leg_iterations(
                    key,strategy_id, iteration, strike_symbol,
                    strike_token, lots, premium, direction,
                    state
                )
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(key,strategy_id,iteration)
                DO
                UPDATE SET
                    strike_symbol = EXCLUDED.strike_symbol,
                    strike_token = EXCLUDED.strike_token,
                    lots = EXCLUDED.lots,
                    premium = EXCLUDED.premium,
                    direction = EXCLUDED.direction,
                    state = EXCLUDED.state
                """
            data = (self.key, self.strategy_id, self.iteration, self.strike_symbol, self.strike_token,
                    self.lots, self.premium, self.direction, self.state)
            DBConnector.execute_query(query, data)
        except Exception as e:
            raise SaveException(f"Failed to save/update the leg_iteration with key '{self.key}' to the database") from e
            logging.exception(e)
            return False
        return True


class Leg:
    def __init__(self, key=None, strategy_id=None, start=None, end=None, config=None, iteration=0):
        #if key is not None and strategy_id is not None and start is not None and end is not None and config is not None:
        logging.info(f"Initializing Leg with config:")
        self.key = key
        self.strategy_id = strategy_id
        self.start_time = start

        self.end_time = end
        self.state = LegStates.CREATED
        self.current_iteration = iteration
        self.index = config['index']
        self.segment = config['segment']
        self.base = config['base']
        self.lot = config['lot']
        # TODO: Calculate the symbol, token & lot size.
        index_spot_symbol = self.index
        self.index_symbol = Utils.get_index_symbol(self.index)
        self.base_symbol = Utils.prepareMonthlyExpiryFuturesSymbol(self.index_symbol) if self.base == "future" else index_spot_symbol
        self.base_token = Instruments.get_instrument_data_by_symbol(self.base_symbol)['instrument_token']
        self.lot_size = Utils.get_lot_size(self.base_symbol)
        self.expiry = config['expiry']
        self.option_type = config['option-type']
        self.entry_type = config['entry_type']
        self.direction = config['action-type']
        self.target = Leg.get_target(config)
        self.stop_loss = Leg.get_stop_loss(config)
        self.trail = Leg.get_trail(config)
        self.wait_and_trade = Leg.get_wait_and_trade(config)
        self.multiple_entry = Leg.get_multiple_entry(config)
        if self.entry_type in (EntryType.ATM_POINTS, EntryType.ATM_PERCENTAGE):
            self.strike = config["strike"]
            self.premium_value = None
            self.closest_premium_type = None
        elif self.entry_type == EntryType.CLOSEST_PREMIUM:
            self.premium_value = float(config["premium-value"])
            self.closest_premium_type = config["closest-premium-type"]
            self.strike = None
        self.iterations: List[LegIteration] = []
        print(self.wait_and_trade,self.target,self.stop_loss,self.multiple_entry,self.trail,self.base_token)



    def load_from_dict(self, fields):
        for key in fields:
            #setattr(self, key, fields[key])
            if fields[key] is not None:
                setattr(self, key, fields[key])

    # TODO: Rewrite the save functions with new attribute.
    #we are adding to db only what we need further.
    def save(self):
        try:

            query = """ INSERT INTO legs(
                    key, strategy_id, index,
                    start_time, end_time, state,
                    current_iteration, direction
                )
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(key,strategy_id)
                DO
                UPDATE SET 
                    index = EXCLUDED.index,
                    start_time = EXCLUDED.start_time,
                    end_time = EXCLUDED.end_time,
                    state = EXCLUDED.state,
                    current_iteration = EXCLUDED.current_iteration,
                    direction = EXCLUDED.direction
                """

            data = (self.key, self.strategy_id, self.index, self.start_time, self.end_time, self.state, self.current_iteration,self.direction)
            DBConnector.execute_query(query, data)

            for iteration in self.iterations:
                iteration.save()

        except Exception as e:
            raise SaveException(f"Failed to save the leg with key '{self.key}' to the database") from e
            logging.exception(e)
            return False
        return True
    def calculate_strike_price(self, _base_price, option_chain):
        selected_price = None

        if self.entry_type in [EntryType.ATM_POINTS, EntryType.ATM_PERCENTAGE]:
            if self.strike == 'atm':
                strike_value = 0
            elif '+' in self.strike:
                offset = int(self.strike.split('+')[1])
                strike_value = offset
            elif '-' in self.strike:
                offset = int(self.strike.split('-')[1])
                strike_value = -offset
            else:
                strike_value = None
        elif self.entry_type == EntryType.CLOSEST_PREMIUM:
            min_strike = None
            max_val = float('inf')
            min_val = float('-inf')
            # Iterate through the option chain to find the closest premium strike
            for strike, prices in option_chain.items():
                ltp = float(prices[f"{self.option_type}_ltp"])
                if ltp is not None:
                    if self.closest_premium_type == ClosestPremiumType.APPROX:
                        diff = abs(ltp - self.premium_value)
                        if diff < max_val:
                            max_val = diff
                            min_strike = strike
                            selected_price = ltp
                    elif self.closest_premium_type == ClosestPremiumType.GREATEROREQUAL and ltp >= self.premium_value:
                        if ltp < max_val:
                            max_val = ltp
                            min_strike = strike
                            selected_price = max_val
                    elif self.closest_premium_type == ClosestPremiumType.LESSEROREQUAL and ltp <= self.premium_value:
                        if ltp > min_val:
                            min_val = ltp
                            min_strike = strike
                            selected_price = min_val

            logging.info(f'selected ltp {selected_price}')
            logging.info(f'strike = {min_strike}{self.option_type}')

        if self.entry_type == EntryType.ATM_POINTS:
            strike_price = Utils.getNearestStrikePrice(_base_price, self.index) + strike_value
        elif self.entry_type == EntryType.ATM_PERCENTAGE:
            strike_price = Utils.getNearestStrikePrice(
                _base_price * (1 + strike_value / 100), self.index)
        elif self.entry_type == EntryType.CLOSEST_PREMIUM:
            strike_price = min_strike

        return strike_price, selected_price

    @staticmethod
    def fetch_leg_from_db(key):
        leg = None
        query = """SELECT * FROM legs where key = %s
                        """
        record = DBConnector.fetchone(query, (key,))
        if record is not None:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iterations = Leg.fetch_leg_iterations_from_db(key)
        return leg

    @staticmethod
    def fetch_leg_iterations_from_db(key, strategy_id):

        query = """SELECT * FROM leg_iterations where key = %s AND strategy_id = %s"""
        records = DBConnector.fetchall(query, (key, strategy_id))
        iterations = []

        for record in records:
            iteration = LegIteration()
            iteration.load_from_dict(record)
            iterations.append(iteration)
        return iterations



    @staticmethod
    def fetch_all_legs_with_strategy_id(strategy_id):
        leg = None
        query = """SELECT * FROM legs where strategy_id = %s"""
        records = DBConnector.fetchall(query, (strategy_id,))
        legs = []

        for record in records:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iterations = Leg.fetch_leg_iterations_from_db(leg.key)
            legs.append(leg)
        return legs

    @staticmethod
    def fetch_leg_states(key, strategy_id):
        query = """SELECT key, state, current_iteration FROM legs where key = %s and strategy_id = %s and state != %s"""
        records = DBConnector.fetchall(query, (key, strategy_id, 'COMPLETE'))
        return records

    @staticmethod
    def fetch_open_legs_with_strategy_id(key, strategy_id, start, end, leg_param):
        leg = None
        query = """SELECT * FROM legs where strategy_id = %s and state != %s"""
        records = DBConnector.fetchall(query, (strategy_id, 'COMPLETE'))
        legs = []
        for record in records:
            leg = Leg(key, strategy_id, start, end, leg_param)
            leg.load_from_dict(record)
            leg.iterations = Leg.fetch_leg_iterations_from_db(leg.key, strategy_id)
            legs.append(leg)
        return legs

    @staticmethod
    def update_state_and_iteration(leg, fetched_leg):
        if fetched_leg:
            for record in fetched_leg:
                leg.state = record['state']
                leg.current_iteration = record['current_iteration']
                logging.info(f"Updated leg: key={leg.key}, state={leg.state}, iteration={leg.current_iteration}")
        else:
            logging.info(f"No active leg found for key={leg.key}, strategy_id={leg.strategy_id}")

    @staticmethod
    def get_target(config):
        return Target(config["target"]["target-type"], config["target"]["target-value"]) if config["target"]["is_enabled"] else None

    @staticmethod
    def get_stop_loss(config):
        return StopLoss(config["stoploss"]["stoploss-type"], config["stoploss"]["stoploss-value"]) if config["stoploss"]["is_enabled"] else None

    @staticmethod
    def get_trail(config):
        return Trail(config["trail"]["trail-type"], config["trail"]["trail-if-value"],
                     config["trail"]["trail-to-value"]) if config["trail"]["is_enabled"] else None

    @staticmethod
    def get_wait_and_trade(config):
        return WaitAndTrade(config["wait-and-trade"]["wait-and-trade-type"],
                            config["wait-and-trade"]["wait-and-trade-value"]) if config["wait-and-trade"][
            "is_enabled"] else None

    @staticmethod
    def get_multiple_entry(config):
        return MultipleEntry(config["multiple_entry"]["type"], config["multiple_entry"]["value"]) if config["multiple_entry"]["is_enabled"] else None
