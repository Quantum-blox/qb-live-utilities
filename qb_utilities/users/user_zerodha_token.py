import json
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging

class UserZerodhaToken:
    def __init__(self, api_key: 'str', api_secret: 'str', request_token=None, access_token=None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.request_token = request_token
        self.access_token = access_token

    def __str__(self):
        return "{} {} {} {} {} {} ".format( self.api_key, self.api_secret, self.request_token)

    @staticmethod
    def get_obj_from_json(data):
        js_data = json.loads(data)
        return UserZerodhaToken(**js_data)
    
    @staticmethod
    def get_obj_from_dict(data):
        return UserZerodhaToken(**data)
    
    @staticmethod
    def get_user_credential(user_id):
        try:
            query = """ SELECT api_key, api_secret FROM user_zerodha_credentials WHERE user_id = %s; """
            params = (user_id, )
            record = DBConnector.fetchone(query, params)
            
            if record == None:
                return None
            else:
                return UserZerodhaToken(**record)
            
        except Exception as e:
            logging.exception(e)
            return None
    
    @staticmethod
    def get_user_access_token(user_id):
        try:
            query = """ SELECT access_token FROM user_zerodha_tokens WHERE user_id = %s; """
            params = (user_id, )
            records = DBConnector.execute_query(query, params)
            
            if records == None:
                return None
            else:
                return records[0]['access_token']
            
        except Exception as e:
            logging.exception(e)
            return None
    
    @staticmethod
    def get_user_request_token(user_id):
        try:
            query = """ SELECT request_token FROM user_zerodha_tokens WHERE user_id = %s; """
            params = (user_id, )
            records = DBConnector.execute_query(query, params)
            
            if records == None:
                return None
            else:
                return records[0]['request_token']
            
        except Exception as e:
            logging.exception(e)
            return None
        
    @staticmethod
    def set_user_access_token(user_id, access_token):
        try:
            query = """ UPDATE user_zerodha_tokens SET access_token = %s, access_token_created_at=now()  WHERE user_id = %s; """
            params = (access_token, user_id, )
            DBConnector.execute_query(query, params)
            
        except Exception as e:
            logging.exception(e)
            return None
