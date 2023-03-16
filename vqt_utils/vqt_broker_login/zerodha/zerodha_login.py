from datetime import datetime
from vqt_utils.logger import logging
from .zerodha_credential import VQTZerodhaCredential
from vqt_utils.broker_login.zerodha_broker.zerodha_broker import ZerodhaBroker

class VQTZerodhaLogin:
    __instance = None
    MAX_ACCESS_TOKEN_EXPIRY_HOUR = 6

    @staticmethod
    def get_instance():
        """ ZerodhaLogin class is singleton class. This method used to get the 
        object of ZerodhaLogin class.

        Returns:
            ZerodhaLogin: Singleton Object
        """
        if VQTZerodhaLogin.__instance == None:
            VQTZerodhaLogin()
        return VQTZerodhaLogin.__instance

    def __init__(self):
        """Contructor for ZerodhaLogin

        Initiate the broker app details from database model

        Raises:
            Exception: ZerodhaLogin is singleton class. So if there is any attempt to 
            create object other than getInstance method, exception will occur.
        """
        if VQTZerodhaLogin.__instance != None:
            raise Exception("This class is a singleton!")
        else:
            VQTZerodhaLogin.__instance = self

        self.broker_app_details = VQTZerodhaCredential.get_vqt_zerodha_credential()

        # Common KiteBroker class to get the broker handle;
        self.__zerodha_broker = ZerodhaBroker(
            api_key=self.broker_app_details.api_key,
            api_secret=self.broker_app_details.api_secret
        )

    def init_login(self):
        """
            This function used to initiate the Zerodha Admin Login. 
            If the last access token has expired, new access token will be generate
            from credential. Otherwise, use the last access token.
        """
        access_token_at = self.broker_app_details.access_token_at

        if access_token_at is None:
            diff = 100
        else:
            diff = ((datetime.now() - access_token_at).total_seconds())/(60*60)

        # If access token created time is more than expired hour, re-created it
        # otherwise re-use it
        if diff > VQTZerodhaLogin.MAX_ACCESS_TOKEN_EXPIRY_HOUR:
            logging.warning('Access Token Expired')
            # get refresh token from saved credential

            self.__zerodha_broker.init_kite_handle_from_credential(
                client_id=self.broker_app_details.client_id,
                password=self.broker_app_details.password,
                totp=self.broker_app_details.totp,
            )

            logging.info(
                'Generated new set of access and request token from credential')

            self.broker_app_details.request_token = self.__zerodha_broker.get_request_token()
            self.broker_app_details.access_token = self.__zerodha_broker.get_access_token()
            self.broker_app_details.access_token_at = datetime.now()

            VQTZerodhaCredential.update_request_token(
                self.broker_app_details.request_token
            )
            VQTZerodhaCredential.update_access_token(
                self.broker_app_details.access_token
            )

        else:
            logging.info('Used previous access token')
            self.__zerodha_broker.init_kite_handle_from_access_token(
                request_token=self.broker_app_details.request_token,
                access_token=self.broker_app_details.access_token,
                is_refresh=True
            )

    def get_broker_handle(self):
        return self.__zerodha_broker.get_broker_handle()
    
    def get_broker_app_details(self):
        return self.broker_app_details
        
