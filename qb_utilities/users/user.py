import json
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging

class User:
    def __init__(self, id, name, **args):
        self.id = id
        self.name = name
            
    @staticmethod
    def get_user_list():
        try:
            query = """ SELECT id, name FROM users """
            records = DBConnector.execute_query(query)
            objs = []
            for record in records:
                objs.append(User(**record))
            return objs
            
        except Exception as e:
            logging.exception(e)
            return None

