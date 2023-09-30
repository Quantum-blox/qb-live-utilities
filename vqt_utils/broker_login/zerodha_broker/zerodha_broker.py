from kiteconnect import KiteConnect
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from pyotp import TOTP
from vqt_utils.logger.logger import logging
import platform
import time
import os


class ZerodhaBroker:
    """ KiteConnectHandler class is used to create and manage kite broker handle and its tokens
    """

    def __init__(self, api_key: 'str', api_secret: 'str', request_token: 'str' = None):
        """Constructor

        Args:
            api_key (str): zerodha API Key
            api_secret (str): zerodha API secret
            request_token (str): Last request token
        """
        self.__api_key = api_key
        self.__api_secret = api_secret
        self.__request_token = None
        self.__access_token = None
        self.__broker_handle = KiteConnect(api_key=self.__api_key)
        self.__is_token_refreshing = False

    def init_kite_handle_from_credential(self, client_id, password, totp):
        """Create request token and access token directly from credential.

        Args:
            client_id (_type_): zerodha credential
            password (_type_): zerodha password
            totp (_type_): zerodha totp pin

        """
        script_directory = os.path.dirname(os.path.abspath(__file__))
        relative_binary_path = '../..'
        binary_path = os.path.join(script_directory, relative_binary_path)
        logging.debug(f'client_id : {client_id}, password : {password}, totp : {totp}')
        os_type = platform.system()
        if os_type == "Windows":
            print("This is a Windows operating system.")
        elif os_type == "Linux":
            print("This is a Linux operating system.")
            chrome_driver_path = os.path.join(binary_path, "dependencies/linux_os/chromedriver")
        elif os_type == "Darwin":
            print("This is a macOS operating system.")
            chrome_driver_path = os.path.join(binary_path, "dependencies/mac_os/chromedriver")
        else:
            print("This is an unknown operating system.")

        options = Options()
        options.headless = True
        options.add_argument("--no-sandbox")
        options.add_argument('--disable-gpu')
        options.add_argument("--disable-dev-shm-usage")

        driver = webdriver.Chrome(executable_path=chrome_driver_path, options=options)
        driver.get(self.__broker_handle.login_url())
        driver.implicitly_wait(30)
        logging.debug(f"self.__brokerHandle.login_url() : {self.__broker_handle.login_url()}")
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.ID, 'userid').send_keys(client_id)
        driver.implicitly_wait(30)
        driver.find_element(By.CSS_SELECTOR, 'button[type=submit]').click()
        driver.implicitly_wait(40)

        # pin = driver.find_element(By.CSS_SELECTOR, "input[placeholder=••••••]")
        pin = driver.find_element(By.XPATH, '//input[@placeholder="••••••"]')
        # TODO: Move it to database for safety

        user_totp = TOTP(totp)
        token = user_totp.now()
        pin.send_keys(token)

        try:
            while True:
                if driver.find_element(By.CSS_SELECTOR, 'button[type=submit]').text != '':
                    break
                driver.implicitly_wait(10)
            driver.find_element(By.CSS_SELECTOR, 'button[type=submit]').click()
            driver.implicitly_wait(10)
        except Exception as a:
            print('exception')

        print('driver.current_url : ', driver.current_url)
        self.__request_token = driver.current_url.split("request_token=")[1][:32]
        driver.quit()

        session = self.__broker_handle.generate_session(self.__request_token, api_secret=self.__api_secret)
        self.__access_token = session['access_token']
        self.enable_auto_refresh_access_token()

    def init_kite_handle_from_request_token(self, request_token):
        """Create access token directly from access token 

        Args:
            request_token (str): request token of zerodha
        """
        self.__request_token = request_token
        self.__broker_handle.generate_session(self.__request_token, self.__api_secret)
        self.enable_auto_refresh_access_token()

    def init_kite_handle_from_access_token(self, request_token, access_token, is_refresh):
        """set access token to kite handle

        Args:
            request_token (str): zerodha request token used to get the access token
            access_token (str): zerodha access token
        """
        self.__request_token = request_token
        self.__access_token = access_token
        self.__broker_handle.set_access_token(access_token)
        if is_refresh:
            self.enable_auto_refresh_access_token()

    def enable_auto_refresh_access_token(self):
        """ On access token expired, renew the access token .
        """
        logging.debug(f'self.api_secret : {self.__api_secret} {self.__request_token}')

        self.__broker_handle.set_session_expiry_hook(self.__auto_refresh_access_token)

    def __auto_refresh_access_token(self):
        try:
            if self.__is_token_refreshing:
                logging.info('Refresh Token is already in progress')
                return
            self.__is_token_refreshing = True
            logging.info('Zerodha auto refresh got triggered')
            resp = self.__broker_handle.renew_access_token(
                self.__request_token,
                api_secret=self.__api_secret
            )

            self.__access_token = resp["access_token"]
            logging.info(f'Zerodha Login successful. accessToken = {resp["access_token"]}')
            self.__is_token_refreshing = False
        except Exception as e:
            logging.critical('Error is __auto_refresh_access_token : ', e)

    def get_broker_handle(self):
        """Getter function to get broker handle

        Returns:
            KiteConnect: kite broker handle
        """
        return self.__broker_handle

    def get_access_token(self):
        """Getter function to get zerodha access token

        Returns:
            str: zerodha access token
        """
        return self.__access_token

    def get_request_token(self):
        """Getter function to get zerodha request token

        Returns:
            str: zerodha request token
        """
        return self.__request_token
