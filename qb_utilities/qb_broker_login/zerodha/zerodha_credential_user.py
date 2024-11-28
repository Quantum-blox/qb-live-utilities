from datetime import datetime
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging
from qb_utilities.users.user import User


class QBZerodhaCredentialUser:

    def __init__(self, user: User):
        
        self.client_id = user.client_id
        self.password = user.password
        self.pin = user.pin
        self.api_key = user.api_key
        self.totp = user.totp
        self.api_secret = user.api_secret
        self.request_token = user.request_token
        self.access_token = user.access_token
        self.access_token_at = user.access_token_at
        self.__user = user

    @staticmethod
    def get_qb_zerodha_credential(user: User):
        try:
            return QBZerodhaCredentialUser(user)
        except Exception as e:
            logging.exception(e)
            return None
   
    def update(self):
        try:
            # self.update_qb_credential('request_token', self.request_token)
            # self.update_qb_credential('access_token', self.access_token)
            self.__user.set_user_access_token(self.access_token)
        except Exception as e:
            logging.exception(e)
            
    def update_request_token(self, request_token):
        try:
            self.update_qb_credential('request_token', request_token)
        except Exception as e:
            logging.exception(e)
    
    def update_access_token(self, access_token):
        try:
            self.update_qb_credential('access_token', access_token)
        except Exception as e:
            logging.exception(e)

    def update_qb_credential(self, key, value):
        try:
            
            self.__user.set_user_access_token(self.access_token)
            # user_table where user=self.client_id 
            query = """ INSERT INTO vqt_zerodha_credential(key, value, created_at, updated_at)
                VALUES(%s, %s, %s, %s)
                ON CONFLICT(key)
                DO
                UPDATE SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at """

            params = (key, value, datetime.now(), datetime.now())
            DBConnector.execute_query(query, params)
        except Exception as e:
            logging.exception(e)
