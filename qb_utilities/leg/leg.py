import json
import logging

from qb_utilities.model.db_connector import DBConnector


class LegIteration:
    def __init__(self):
        self.key = None
        self.strategy_id=None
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
            data = (self.key,self.strategy_id, self.iteration, self.strike_symbol, self.strike_token,
                    self.lots, self.premium, self.direction, self.state)
            DBConnector.execute_query(query, data)
        except Exception as e:
            logging.exception(e)
            return False
        return True


class Leg:

    def __init__(self):
        self.key = None
        self.strategy_id = None
        self.index = None
        self.start_time = None
        self.end_time = None
        self.state = None
        self.current_iteration = None
        self.direction = None
        self.multiple_entry = None
        self.wait_and_trade = None
        self.iterations = []

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    def save(self):
        try:
            # Re-serialize multiple_entry if it's not None and is a dict
            if isinstance(self.multiple_entry, dict):
                self.multiple_entry = json.dumps(self.multiple_entry)

            if isinstance(self.wait_and_trade, dict):
                self.wait_and_trade = json.dumps(self.wait_and_trade)

            query = """ INSERT INTO legs(
                    key, strategy_id, index,
                    start_time, end_time, state,
                    current_iteration,direction,multiple_entry,wait_and_trade
                )
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(key,strategy_id)
                DO
                UPDATE SET 
                    index = EXCLUDED.index,
                    start_time = EXCLUDED.start_time,
                    end_time = EXCLUDED.end_time,
                    state = EXCLUDED.state,
                    current_iteration = EXCLUDED.current_iteration,
                    direction = EXCLUDED.direction,
                    multiple_entry = EXCLUDED.multiple_entry,
                    wait_and_trade = EXCLUDED.wait_and_trade
                """

            data = (self.key, self.strategy_id, self.index, self.start_time, self.end_time, self.state, self.current_iteration,self.direction,self.multiple_entry,self.wait_and_trade)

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
    def fetch_leg_iterations_from_db(key,strategy_id):

        query = """SELECT * FROM leg_iterations where key = %s AND strategy_id = %s"""
        records = DBConnector.fetchall(query, (key,strategy_id))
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
            leg.iterations = Leg.fetch_leg_iterations_from_db(leg.key,strategy_id)
            legs.append(leg)
        return legs
