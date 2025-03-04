import io

from kiteconnect import KiteConnect
from qb_utilities.users.user import User
from qb_utilities.logger import logging
from qb_utilities.qb_broker_login.zerodha.zerodha_login import QBZerodhaLogin
from qb_utilities.utils.utils import Utils, DBConnector
from qb_utilities.config.config import VisenDatabaseConfig
from time import sleep
from datetime import datetime, timedelta, date

import json
import os

from twisted.names.client import query

DEBUG = True
class Instruments:
    instruments_list = None
    symbol_to_instrument_map = None
    token_to_instrument_map = None
    fetched_today = False  # Flag to indicate if instruments were fetched today
    def __init__(self):
        self.instrument_token = None
        self.name = None
        self.instrument_type = None
        self.tradingsymbol = None
        self.exchange_token = None
        self.last_price = 0
        self.expiry = None
        self.strike = 0
        self.tick_size = 0
        self.lot_size = 0
        self.segment = None
        self.exchange = None
        self.last_fetched_date = None

    def load_from_dict(self, fields):
        for key in fields:
            setattr(self, key, fields[key])

    @staticmethod
    def fetch_instruments_from_server(retry=0):
        instruments_list = []
        current_date = date.today() #- timedelta(days=1)

        try:
            # Used QB Zerodha credential to get the broker handle
            # QBZerodhaLogin.get_instance().init_login()
            # broker_handle = QBZerodhaLogin.get_instance().get_broker_handle()
            user_list = User.get_user_list()
            # TODO : rewrite to get_admin_user()
            if not user_list:
                logging.error("No active users found in the database.")
                raise Exception("No active users available for operations.")

            broker_app_details = {
                user.client_id: {
                    "client_id": user.client_id,
                    "api_key": user.api_key,
                    "access_token": user.access_token,
                }
                for user in user_list
            }

            first_user = broker_app_details.get("ZH1892", None)

            if first_user:
                user_client_id = first_user.get("client_id")
                user_api_key = first_user.get("api_key")
                user_access_token = first_user.get("access_token")
            kite = KiteConnect(api_key=user_api_key)
            kite.set_access_token(user_access_token)
            logging.info('Going to fetch instruments from server...')
            instruments_list_nse = kite.instruments('NSE')
            instruments_list_nfo = kite.instruments('NFO')
            # Add FnO instrument list to the main list
            instruments_list.extend(instruments_list_nse)
            instruments_list.extend(instruments_list_nfo)
            query = "DELETE FROM instruments_fetch"
            DBConnector.execute_query(query)
            query = "INSERT INTO instruments_fetch (fetched_date) VALUES (%s)"
            DBConnector.execute_query(query,(current_date,))
            logging.info(f'Fetched {len(instruments_list)} instruments from server.')

        except Exception as e:
            logging.exception(f"Exception while fetching instruments from server {e}")
            if retry != 3:
                sleep(1)
                return Instruments.fetch_instruments_from_server(retry=retry + 1)
        return instruments_list

    @staticmethod
    def save_instruments(instruments=[]):
        # instrumentsFilepath = 'instruments.json'
        # with open(instrumentsFilepath, 'w') as isdFile:
        #   json.dump(instruments, isdFile, indent=2, default=str)
        # logging.info(f'Instruments: Saved {len(instruments)} instruments to file {instrumentsFilepath}')
        conn = DBConnector.get_connection()
        cursor = conn.cursor()


        # Prepare data for bulk insert
        buffer = io.StringIO()
        for instrument in instruments:
            expiry = instrument.get('expiry', None)
            if expiry == "":
                expiry = None  # Set expiry to None if it is an empty string

            row = (
                instrument.get('instrument_token'),
                instrument.get('exchange_token'),
                instrument.get('tradingsymbol'),
                instrument.get('name'),
                instrument.get('last_price', 0.0),
                expiry,  # Handle empty expiry by storing as NULL
                instrument.get('strike', 0.0),
                instrument.get('tick_size', 0.0),
                instrument.get('lot_size', 0),
                instrument.get('instrument_type'),
                instrument.get('segment'),
                instrument.get('exchange')
            )
            # Convert row to a CSV-style line
            buffer.write('\t'.join([str(x) if x is not None else '\\N' for x in row]) + '\n')

        buffer.seek(0)  # Move cursor to start of the buffer

        # Perform the COPY operation from the in-memory buffer
        try:
            cursor.copy_from(buffer, 'instruments', sep='\t', null='\\N', columns=(
                'instrument_token', 'exchange_token', 'tradingsymbol', 'name', 'last_price', 'expiry',
                'strike', 'tick_size', 'lot_size', 'instrument_type', 'segment', 'exchange'
            ))
            conn.commit()
            logging.info(f'Successfully saved {len(instruments)} instruments to the database.')
        except Exception as e:
            logging.error(f"Error during bulk insert: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()



    # @staticmethod
    # def shouldFetchFromServer():
    #   timestamps = get_timestamps_data()
    #   if 'instrumentsLastSavedAt' not in timestamps:
    #     return True
    #   lastSavedTimestamp = timestamps['instrumentsLastSavedAt']
    #   nowEpoch = Utils.getEpoch()
    #   if nowEpoch - lastSavedTimestamp >= 24 * 60* 60:
    #     logging.info("Instruments: shouldFetchFromServer() returning True as its been 24 hours since last fetch.")
    #     return True
    #   return False

    @staticmethod
    def fetch_instruments():
        #date_file = 'instruments_date.txt'
        current_date = date.today() #- timedelta(days=1)
        query="SELECT fetched_date FROM instruments_fetch"
        result=DBConnector.fetchone(query)
        saved_date = result['fetched_date']

        # if os.path.exists(date_file):
        #     with open(date_file, 'r') as f:
        #         saved_date_str = f.read().strip()
        #         saved_date = datetime.strptime(saved_date_str, '%Y-%m-%d').date()
        # else:
        #     saved_date = None
        if Instruments.instruments_list and saved_date == current_date:
            return Instruments.instruments_list

        if saved_date != current_date:
            query = "DELETE FROM instruments"
            DBConnector.fetchall(query)
            logging.info("Instruments deleted from db due to data is not from the current date, fetching new data from server.")
            instruments_list = Instruments.fetch_instruments_from_server()
            # Save instruments to file locally
            if len(instruments_list) > 0:
                Instruments.save_instruments(instruments_list)

        instruments_list = Instruments.load_instruments()
        if len(instruments_list) == 0:
            logging.error("Could not fetch/load instruments data. Hence exiting the app.")
            exit(-2)

        Instruments.symbol_to_instrument_map = {}
        Instruments.token_to_instrument_map = {}
        for isd in instruments_list:
            tradingsymbol = isd['tradingsymbol']
            instrumentToken = isd['instrument_token']
            # logging.info('%s = %d', tradingsymbol, instrumentToken)
            Instruments.symbol_to_instrument_map[tradingsymbol] = isd
            Instruments.token_to_instrument_map[instrumentToken] = isd

        logging.info(f'Fetching instruments done. Instruments count = {len(instruments_list)}, Instruments saved_date = {saved_date}')
        Instruments.instruments_list = instruments_list  # assign the list to static variable

        return instruments_list

    @staticmethod
    def load_instruments(name):
        # instrumentsFilepath = os.path.join('instruments.json')
        # if os.path.exists(instrumentsFilepath) == False:
        #   logging.debug(f'Instruments: instrumentsFilepath %s does not exist {instrumentsFilepath}')
        #   return [] # returns empty list
        #
        # isdFile = open(instrumentsFilepath, 'r')
        # instruments = json.loads(isdFile.read())
        """
        Fetches the trades based on strategy_id
        """
            
        if not name:
            print(f"Warning: In load_instruments - Invalid parameters - name={name}")
            return None
        try:
            
            query = """SELECT search_instruments_by_name(%s)"""
            param = (name,)
            records = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
            if not records:
                print(f"Warning: In load_instruments - No order found for name={name}")
                return None
            records = records[0]["search_instruments_by_name"]
            
            if DEBUG:
                print("In load_instruments output:", len(records))
            istruments_list = []
            for record in records:
                instrument = Instruments()
                instrument.load_from_dict(record)
                istruments_list.append(instrument)
            return istruments_list
        
        except Exception as ex:
            print(f"Exception: Unexpected Error in load_instruments - {ex}")
        query = "SELECT search_instruments_by_name(%s)"
        param = (name,)

        instruments = DBConnector.fetchall(query, param, config=VisenDatabaseConfig)
        # logging.info(f'instruments {instruments[0]} {type(instruments)}')

        # instruments_list = []
        # for row in instruments:
        #     instruments_list.append({
        #         'instrument_token': row['instrument_token'],
        #         'exchange_token': row['exchange_token'],
        #         'tradingsymbol': row['tradingsymbol'],
        #         'name': row['name'],
        #         'last_price': row['last_price'],
        #         'expiry': row['expiry'] if row['expiry'] is not None else "",
        #         # Convert NULL expiry back to an empty string
        #         'strike': row['strike'],
        #         'tick_size': row['tick_size'],
        #         'lot_size': row['lot_size'],
        #         'instrument_type': row['instrument_type'],
        #         'segment': row['segment'],
        #         'exchange': row['exchange']
        #     })
        # logging.info(f'Loaded {len(instruments_list)} instruments from DB.')
        # return instruments_list
        # # logging.info(f'Instruments: loaded {len(instruments)} instruments from file {instrumentsFilepath}')
        # # return instruments


    @staticmethod
    def get_instrument_data_by_symbol(tradingsymbol):
        
        if not tradingsymbol:
            print(f"Warning: In get_instrument_data_by_symbol - Invalid parameters - tradingsymbol={tradingsymbol}")
            return None
        try:
            
            query = """SELECT get_instruments_by_tradingsymbol(%s)"""
            param = (tradingsymbol,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            print(record)
            if not record:
                print(f"Warning: In get_instrument_data_by_symbol - No order found for tradingsymbol={tradingsymbol}")
                return None
            record = record["get_instruments_by_tradingsymbol"][0]
            if DEBUG:
                print("In get_instrument_data_by_symbol output:", record)
            
            if record is not None:
                instrument = Instruments()
                instrument.load_from_dict(record)
                return instrument
            else:
                return None
            
        
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_instrument_data_by_symbol - {ex}")
        # logging.info(f'tradingsymbol: {tradingsymbol}')
        # return Instruments.symbol_to_instrument_map[tradingsymbol]

    @staticmethod
    def get_instrument_data_by_token(instrument_token):
        # return Instruments.token_to_instrument_map[instrument_token]
        if not instrument_token:
            print(f"Warning: In get_instrument_data_by_token - Invalid parameters - instrument_token={instrument_token}")
            return None
        try:
            
            query = """SELECT get_instruments_by_instrumenttoken(%s)"""
            param = (instrument_token,)
            record = DBConnector.fetchone(query, param, config=VisenDatabaseConfig)
            print(record)
            if not record:
                print(f"Warning: In get_instrument_data_by_token - No order found for instrument_token={instrument_token}")
                return None
            record = record["get_instruments_by_instrumenttoken"][0]
            if DEBUG:
                print("In get_instrument_data_by_token output:", record)
            
            if record is not None:
                instrument = Instruments()
                instrument.load_from_dict(record)
                return instrument
            else:
                return None
            
        
        except Exception as ex:
            print(f"Exception: Unexpected Error in get_instrument_data_by_token - {ex}")

    @staticmethod
    def get_monthly_expiry_future_symbol(input_symbol):
        expiry_datetime = Utils.getMonthlyExpiryDayDate()
        expiry_marketendtime = Utils.getMarketEndTime(expiry_datetime)
        now = datetime.now()
        if now > expiry_marketendtime:
            # increasing today date by 20 days to get some day in next month passing to getMonthlyExpiryDayDate()
            expiry_datetime = Utils.getMonthlyExpiryDayDate(now + timedelta(days=20))

        symbol = input_symbol + expiry_datetime.strftime('%y%b').upper() + 'FUT'
        logging.info(f'prepareMonthlyExpiryFuturesSymbol[{input_symbol}] = {symbol}')
        return symbol
