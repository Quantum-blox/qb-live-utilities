import logging

from vqt_utils.leg.leg_parameters import WaitAndTrade, MultipleEntry, Trail, StopLoss, Target
from vqt_utils.model.db_connector import DBConnector
from vqt_utils.utils.utils import Utils


class LegIteration:
    def __init__(self):
        self.leg_uid = None
        self.iteration = None
        self.strike_symbol = None
        self.strike_token = None
        self.premium = None
        self.lots = None
        self.direction = None
        self.state = None

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    def save(self):
        try:
            query = """ INSERT INTO leg_iteration(
                    leg_uid, iteration, strike_symbol, 
                    strike_token, lots, premium, direction, 
                    state
                )
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(iteration)
                DO
                UPDATE SET leg_uid = EXCLUDED.leg_uid,
                    iteration = EXCLUDED.iteration,
                    strike_symbol = EXCLUDED.strike_symbol,
                    strike_token = EXCLUDED.strike_token,
                    lots = EXCLUDED.lots,
                    premium = EXCLUDED.premium,
                    direction = EXCLUDED.direction,
                    state = EXCLUDED.state
                """
            data = (str(self.leg_uid), self.iteration, self.strike_symbol, self.strike_token,
                    self.lots, self.premium, self.direction, self.state)
            DBConnector.execute_query(query, data)
            return True
        except Exception as e:
            logging.exception(e)
            return False
        pass


class Leg:

    def __init__(self):
        self.leg_uid = Utils.generateTradeID()
        self.key = None
        self.strategy_id = None
        self.index = None
        self.start_time = None
        self.end_time = None
        self.state = None
        self.current_iteration = None
        self.iterations = []

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    @property
    def save(self):
        try:
            query = """ INSERT INTO leg(
                    leg_uid,key,strategy_id,index,
                    start_time,end_time,state
                )
                VALUES(%s,%s,%s,%s,%s,%s)
                ON CONFLICT(leg_uid)
                DO
                UPDATE SET key = EXCLUDED.key,
                    strategy_id = EXCLUDED.strategy_id,
                    index = EXCLUDED.index,
                    start_time = EXCLUDED.start_time,
                    end_time = EXCLUDED.end_time,
                    state = EXCLUDED.state,
                    current_iteration = EXCLUDED.current_iteration
                """
            data = (str(self.leg_uid), self.key, self.strategy_id, self.index, self.start_time, self.end_time, self.state, self.current_iteration)
            DBConnector.execute_query(query, data)

            for iteration in self.iterations:
                iteration.save()

            return True
        except Exception as e:
            logging.exception(e)
            return False

    @staticmethod
    def fetch_leg_from_db(uid):
        leg = None
        query = """SELECT * FROM leg where leg_uid = %s
                        """
        record = DBConnector.fetchone(query, (uid,))
        if record is not None:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iteration = Leg.fetch_leg_iterations_from_db(uid)
        return leg

    @staticmethod
    def fetch_leg_iterations_from_db(uid):

        query = """SELECT * FROM leg_iterations where leg_uid = %s
                """
        records = DBConnector.fetchall(query, (uid,))
        iterations = []

        for record in records:
            iteration = LegIteration()
            iteration.load_from_dict(record)
            iterations.append(iteration)
        return iterations

    @staticmethod
    def fetch_all_legs_with_strategy_id(strategy_id):
        leg = None
        query = """SELECT * FROM leg where strategy_id = %s"""
        records = DBConnector.fetchall(query, (strategy_id,))
        legs = []

        for record in records:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iteration = Leg.fetch_leg_iterations_from_db(leg.leg_uid)
            legs.append(leg)
        return legs

    @staticmethod
    def fetch_open_legs_with_strategy_id(strategy_id):
        leg = None
        query = """SELECT * FROM leg where strategy_id = %s and status != %s"""
        records = DBConnector.fetchall(query, (strategy_id, 'COMPLETE'))
        legs = []

        for record in records:
            leg = Leg()
            leg.load_from_dict(record)
            leg.iteration = Leg.fetch_leg_iterations_from_db(leg.leg_uid)
            legs.append(leg)
        return legs
