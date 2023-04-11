from vqt_utils.logger import logging
from vqt_utils.vqt_broker_login.zerodha.zerodha_login import VQTZerodhaLogin
from vqt_utils.utils.utils import Utils
from time import sleep
from datetime import datetime, timedelta
import json

class Instruments:
  instruments_list = None
  symbol_to_instrument_map = None
  token_to_instrument_map = None

  @staticmethod
  def fetch_instruments_from_server(retry=0):
    instruments_list = []
    try:
      # Used VQT Zerodha credential to get the broker handle
      VQTZerodhaLogin.get_instance().init_login()
      broker_handle = VQTZerodhaLogin.get_instance().get_broker_handle()
      logging.info('Going to fetch instruments from server...')
      instruments_list_nse = broker_handle.instruments('NSE')
      instruments_list_nfo = broker_handle.instruments('NFO')
      # Add FnO instrument list to the main list
      instruments_list.extend(instruments_list_nse)
      instruments_list.extend(instruments_list_nfo)
      logging.info(f'Fetched {len(instruments_list)} instruments from server.')
      
    except Exception as e:
      logging.exception(f"Exception while fetching instruments from server {e}")
      if retry != 3:
        sleep(1)
        return Instruments.fetch_instruments_from_server(retry=retry+1)
    return instruments_list

  @staticmethod
  def save_instruments(instruments = []):
    instrumentsFilepath = 'instruments.json'
    with open(instrumentsFilepath, 'w') as isdFile:
      json.dump(instruments, isdFile, indent=2, default=str)
    logging.info(f'Instruments: Saved {len(instruments)} instruments to file {instrumentsFilepath}')

    
  @staticmethod
  def load_instruments():

    #ToDo Sankar: Move fetched instruments to DB 
    instruments_list = Instruments.fetch_instruments_from_server()

    if len(instruments_list) == 0:
      logging.error("Could not fetch/load instruments data. Hence exiting the app.")
      raise Exception("Could not fetch/load instruments data. Hence exiting the app.")
    
    Instruments.symbol_to_instrument_map = {}
    Instruments.token_to_instrument_map = {}
    for isd in instruments_list:
      tradingsymbol = isd['tradingsymbol']
      instrument_token = isd['instrument_token']
      Instruments.symbol_to_instrument_map[tradingsymbol] = isd
      Instruments.token_to_instrument_map[instrument_token] = isd
      
    if len(instruments_list) > 0:
      Instruments.save_instruments(instruments_list)
    
    logging.info(f'Fetching instruments done. Instruments count = {len(instruments_list)}')
    return instruments_list

  @staticmethod
  def get_instrument_data_by_symbol(tradingsymbol):
    print('Instruments.symbol_to_instrument_map : ',Instruments.symbol_to_instrument_map[tradingsymbol])
    return Instruments.symbol_to_instrument_map[tradingsymbol]

  @staticmethod
  def get_instrument_data_by_token(instrument_token):
    return Instruments.token_to_instrument_map[instrument_token]
  
  @staticmethod
  def get_monthly_expiry_future_symbol(input_symbol):
    expiry_datetime = Utils.getMonthlyExpiryDayDate()
    expiry_marketendtime = Utils.getMarketEndTime(expiry_datetime)
    now = datetime.now()
    if now > expiry_marketendtime:
      # increasing today date by 20 days to get some day in next month passing to getMonthlyExpiryDayDate()
      expiry_datetime = Utils.getMonthlyExpiryDayDate(now + timedelta(days=20))
        
    symbol = input_symbol + expiry_datetime.strftime('%y%b').upper()+ 'FUT'
    logging.info(f'prepareMonthlyExpiryFuturesSymbol[{input_symbol}] = {symbol}')  
    return symbol
    