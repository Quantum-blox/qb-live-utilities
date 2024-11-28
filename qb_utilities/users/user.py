import json
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging

class User:
    def __init__(self, client_id: 'str', password: 'str', api_key: 'str', api_secret: 'str',  totp: 'str', broker: 'str', strategies: 'list', request_token=None, access_token=None):
        self.client_id = client_id
        self.password = password
        self.api_key = api_key
        self.api_secret = api_secret
        self.request_token = request_token
        self.access_token = access_token
        self.broker = broker
        self.access_token_at = None
        self.totp = totp
        self.pin = None
        self.strategies = strategies #self.get_user_subscription()         
        
    @staticmethod
    def get_user_list():
        try:
            query = """ SELECT client_id, password, api_key, api_secret, totp FROM users """
            # records = DBConnector.execute_query(query)
            
            # records =[{ 'client_id' : 'ZH1892', 'password' : 'Harry@1823', 'api_secret': '320nqx1dlkl5knv3yw7ww7crxsxneaeo', 'totp': 'EPCMZ6HFJ4UALCXFTBY2FX34L4UILNHI', 'strategies' : ['TSS-NF', 'NIFTY-TSS'], 'broker' : 'zerodha', "api_key": "b5zgfra8wpvorjbg"}, 
            #           { 'client_id' : 'RH1313', 'password' : 'Harry@1823', 'api_secret': '320nqx1dlkl5knv3yw7ww7crxsxneaeo', 'totp': 'EPCMZ6HFJ4UALCXFTBY2FX34L4UILNHI', 'strategies' : ['TSS-NF', 'option_buy'], 'broker' : 'zerodha', "api_key": "lgt0ypmpqoxl25mf"},
            #           { 'client_id' : 'TEST01', 'password' : 'Harry@1823', 'api_secret': '320nqx1dlkl5knv3yw7ww7crxsxneaeo', 'totp': 'EPCMZ6HFJ4UALCXFTBY2FX34L4UILNHI', 'strategies' : ['TSS-NF', 'option_buy', 'BANKNIFTY-TSS'], 'broker' : 'zerodha', "api_key": "b5zgfra8wpvorjbg"}]  
            
            records =[{ 'client_id' : 'RH1313', 'password' : 'Harry@1823', 'api_secret': '320nqx1dlkl5knv3yw7ww7crxsxneaeo', 'totp': 'EPCMZ6HFJ4UALCXFTBY2FX34L4UILNHI', 'strategies' : ['TSS-NF', 'option_buy'], 'broker' : 'zerodha', "api_key": "lgt0ypmpqoxl25mf"}]  
            
            objs = []
            for record in records:
                objs.append(User(**record))
            return objs
            
        except Exception as e:
            logging.exception(e)
            return None      
       
   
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
            params = (self.user_id, )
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
            params = (self.user_id, )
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
            params = (access_token, self.user_id, )
            DBConnector.execute_query(query, params)
            
        except Exception as e:
            logging.exception(e)
            return None

