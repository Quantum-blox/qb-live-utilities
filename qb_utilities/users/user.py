import json
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging
from qb_utilities.config.config import VisenDatabaseConfig
from datetime import datetime

class User:
    # def __init__(self, client_id: 'str', password: 'str', api_key: 'str', api_secret: 'str',  totp: 'str', broker: 'str', strategies: 'list', request_token=None, access_token=None):
    def __init__(self, broker_clientid: 'str', password: 'str', apikey: 'str', apisecret: 'str',  totp: 'str', brokername: 'str', strategies: 'list', strategies_id: 'list', request_token=None, access_token=None, last_login=None):
        self.client_id = broker_clientid
        self.password = password
        self.api_key = apikey
        self.api_secret = apisecret
        self.request_token = request_token
        self.access_token = access_token
        self.broker = brokername
        self.access_token_at = datetime.strptime(last_login,'%Y-%m-%dT%H:%M:%S') 
        self.totp = totp
        self.pin = None
        self.strategies = strategies
        self.strategies_id = strategies_id
        
    @staticmethod
    def get_user_list():
        try:
            query = """SELECT get_active_broker_details()"""
            records = DBConnector.execute_query(query, config=VisenDatabaseConfig)
            records = records[0]['get_active_broker_details']

            objs = []
            for record in records:               
                objs.append(User(**record))
            return objs
            
        except Exception as e:
            logging.exception(e)
            return None      
       
    @staticmethod
    def get_master_list():
        try:
            query = """SELECT get_master_account_details()"""
            records = DBConnector.execute_query(query, config=VisenDatabaseConfig)
            records = records[0]['get_master_account_details']

            objs = []
            for record in records:               
                objs.append(User(**record))
            return objs
            
        except Exception as e:
            logging.exception(e)
            return None

    @staticmethod
    def get_master_apikey_accesstoken():
        user_list = User.get_master_list()
        if not user_list:
            logging.error("No active users found in the database.")
            raise Exception("No active users available for operations.")
        first_user = user_list[0]
        user_api_key, user_access_token = first_user.api_key, first_user.access_token
        return user_api_key, user_access_token

    def get_user_subscription(self):
        try:
            query = """
                SELECT strategy_id, user_id 
                FROM strategy_subscription 
                WHERE user_id = %s; 
            """
            params = (self.client_id, )
            records = DBConnector.execute_query(query, params)
            
            strategies = []
            
            for record in records:
                strategies.append(record['strategy_id'])
            
            return strategies
            
        except Exception as e:
            logging.exception(e)
            return None
        

    def get_user_credential(self):
        try:
            query = """ SELECT api_key, api_secret FROM user_zerodha_credentials WHERE user_id = %s; """
            params = (self.client_id, )
            record = DBConnector.fetchone(query, params)
            
            if record == None:
                return None
            else:
                return {'api_key' : record['api_key'], 'api_secret' : record['api_secret']}
            
        except Exception as e:
            logging.exception(e)
            return None
    
    def get_user_access_token(self):
        try:
            query = """ SELECT access_token FROM user_zerodha_tokens WHERE user_id = %s; """
            params = (self.client_id, )
            records = DBConnector.execute_query(query, params)
            
            if records == None:
                return None
            else:
                return records[0]['access_token']
            
        except Exception as e:
            logging.exception(e)
            return None
    
    def get_user_request_token(self):
        try:
            query = """ SELECT request_token FROM user_zerodha_tokens WHERE user_id = %s; """
            params = (self.client_id, )
            records = DBConnector.execute_query(query, params)
            
            if records == None:
                return None
            else:
                return records[0]['request_token']
            
        except Exception as e:
            logging.exception(e)
            return None
        
    def set_user_access_token(self, access_token):
        try:
            query = """ UPDATE user_zerodha_tokens SET access_token = %s, access_token_created_at=now()  WHERE user_id = %s; """
            query = """ SELECT public.update_access_token( 'clientid', 'access token', 'request token';"""
            params = (access_token, self.client_id, )
            DBConnector.execute_query(query, params)
            
        except Exception as e:
            logging.exception(e)
            return None
        
    def set_user_tokens(self, access_token, request_token):
        try:
            query = """ SELECT public.update_access_token( %s, %s, %s);"""
            params = (self.client_id, access_token, request_token)
            DBConnector.execute_query(query, params, config=VisenDatabaseConfig)
            
        except Exception as e:
            logging.exception(e)
            return None
        

    
    def get_strategy_lots_dict(clientid, strategynames):
        try:
            query = """
                SELECT s AS strategyname,
                    COALESCE(public.get_quantity(%s, s.strategyname), 0) AS lot_size
                FROM unnest(%s::text[]) AS s(strategyname)
            """
            params = (clientid, strategynames)

            records = DBConnector.execute_query(query, params)
            result = {row["strategyname"]: row["lot_size"] for row in records}
            return result

        except Exception as e:
            logging.error(f"Error in get_strategy_lots_dict: {e}")
            return {strategy: 0 for strategy in strategynames}


    