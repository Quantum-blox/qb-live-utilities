import json
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging

class UserSubscription:
    def __init__(self, user_id, strategies, **args):
        self.user_id = user_id
        self.strategies = strategies

    def __str__(self):
        return "{} {}".format(self.user_id, self.strategy_id)
   
    @staticmethod
    def get_user_subscription(user_id):
        try:
            query = """
                SELECT strategy_id, user_id 
                FROM strategy_subscription 
                WHERE user_id = %s; 
            """
            params = (user_id, )
            records = DBConnector.execute_query(query, params)
            
            strategies = []
            
            for record in records:
                strategies.append(record['strategy_id'])
            
            return UserSubscription(user_id=user_id, strategies=strategies)
            
        except Exception as e:
            logging.exception(e)
            return None