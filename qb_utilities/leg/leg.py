import json
import logging
from typing import List

from qb_utilities.model.db_connector import DBConnector
from qb_utilities.leg.leg_parameters import Target, Trail, StopLoss, WaitAndTrade, MultipleEntry
from qb_utilities.leg.leg_events import LegStates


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
            logging.exception(e)
            return False
        return True


class Leg:

    def __init__(self, key, strategy_id, start, end, config, iteration=0):
        self.key = key
        self.strategy_id = strategy_id
        self.index = config['index']
        self.start_time = start
        self.end_time = end
        self.state = LegStates.CREATED
        self.current_iteration = iteration
        self.direction = config['action-type']
        self.iterations: List[LegIteration] = []
        self.target = Leg.get_target(config)
        self.stop_loss = Leg.get_stop_loss(config)
        self.trail = Leg.get_trail(config)
        self.wait_and_trade = Leg.get_wait_and_trade(config)
        self.multiple_entry = Leg.get_multiple_entry(config)

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    def save(self):
        try:
            # Re-serialize multiple_entry if it's not None and is a dict
            if isinstance(self.multiple_entry, dict):
                self.multiple_entry = json.dumps(self.multiple_entry)

            query = """ INSERT INTO legs(
                    key, strategy_id, index,
                    start_time, end_time, state,
                    current_iteration,direction,multiple_entry
                )
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(key,strategy_id)
                DO
                UPDATE SET 
                    index = EXCLUDED.index,
                    start_time = EXCLUDED.start_time,
                    end_time = EXCLUDED.end_time,
                    state = EXCLUDED.state,
                    current_iteration = EXCLUDED.current_iteration,
                    direction=EXCLUDED.direction,
                    multiple_entry=EXCLUDED.multiple_entry
                """

            data = (self.key, self.strategy_id, self.index, self.start_time, self.end_time,
                    self.state, self.current_iteration, self.direction, self.multiple_entry)

            DBConnector.execute_query(query, data)

            for iteration in self.iterations:
                iteration.save()

        except Exception as e:
            logging.exception(e)
            return False
        return True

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
    def fetch_open_legs_with_strategy_id(strategy_id):
        leg = None
        query = """SELECT * FROM legs where strategy_id = %s and state != %s"""
        records = DBConnector.fetchall(query, (strategy_id, 'COMPLETE'))
        legs = []
        for record in records:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iterations = Leg.fetch_leg_iterations_from_db(
                leg.key, strategy_id)
            legs.append(leg)
        return legs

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
