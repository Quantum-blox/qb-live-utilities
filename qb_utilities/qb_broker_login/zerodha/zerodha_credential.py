from datetime import datetime
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging


class QBZerodhaCredential:

    def __init__(self, client_id, password, pin, api_key, api_secret, totp, request_token=None, access_token=None,
                 access_token_at=None, **args):
        self.client_id = client_id
        self.password = password
        self.pin = pin
        self.api_key = api_key
        self.totp = totp
        self.api_secret = api_secret
        self.request_token = request_token
        self.access_token = access_token
        self.access_token_at = access_token_at

    @staticmethod
    def get_qb_zerodha_credential():
        try:
            query = """ SELECT key, value, updated_at FROM vqt_zerodha_credential """
            records = DBConnector.execute_query(query)
            credentials = {}
            for record in records:
                credentials[record['key']] = record['value']
                if record['key'] == 'access_token':
                    credentials['access_token_at'] = record['updated_at']

            return QBZerodhaCredential(**credentials)

        except Exception as e:
            logging.exception(e)
            return None

    @staticmethod
    def update_request_token(request_token):
        try:
            QBZerodhaCredential.update_qb_credential('request_token', request_token)
        except Exception as e:
            logging.exception(e)

    @staticmethod
    def update_access_token(access_token):
        try:
            QBZerodhaCredential.update_qb_credential('access_token', access_token)
        except Exception as e:
            logging.exception(e)

    @staticmethod
    def update_qb_credential(key, value):
        try:
            query = """ INSERT INTO vqt_zerodha_credential(key, value, created_at, updated_at)
                VALUES(%s, %s, %s, %s)
                ON CONFLICT(key)
                DO
                UPDATE SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at """

            params = (key, value, datetime.now(), datetime.now())
            DBConnector.execute_query(query, params)
        except Exception as e:
            logging.exception(e)
