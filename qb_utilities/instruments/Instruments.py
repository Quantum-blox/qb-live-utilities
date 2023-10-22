import os
import json
from qb_utilities.logger import logging
from qb_utilities.config.config import get_server_config, get_timestamps_data, save_timestamps_data
from qb_utilities.qb_broker_login.zerodha.zerodha_login import QBZerodhaLogin
from time import sleep
# from utils.Utils import Utils

class Instruments:
  instrumentsList = None
  symbolToInstrumentMap = None
  tokenToInstrumentMap = None

  @staticmethod
  def shouldFetchFromServer():
    return True
    timestamps = get_timestamps_data()
    if 'instrumentsLastSavedAt' not in timestamps:
      return True
    lastSavedTimestamp = timestamps['instrumentsLastSavedAt']
    nowEpoch = Utils.getEpoch()
    if nowEpoch - lastSavedTimestamp >= 24 * 60* 60:
      logging.info("Instruments: shouldFetchFromServer() returning True as its been 24 hours since last fetch.")
      return True
    return False

  @staticmethod
  def updateLastSavedTimestamp():
    pass
    # timestamps = get_timestamps_data()
    # timestamps['instrumentsLastSavedAt'] = Utils.getEpoch()
    # save_timestamps_data(timestamps)

  @staticmethod
  def loadInstruments():
    serverConfig = get_server_config()
    instrumentsFilepath = os.path.join(serverConfig['deployDir'], 'instruments.json')
    if os.path.exists(instrumentsFilepath) == False:
      logging.debug(f'Instruments: instrumentsFilepath %s does not exist {instrumentsFilepath}')
      return [] # returns empty list

    isdFile = open(instrumentsFilepath, 'r')
    instruments = json.loads(isdFile.read())
    logging.info(f'Instruments: loaded {len(instruments)} instruments from file {instrumentsFilepath}')
    return instruments

  @staticmethod
  def saveInstruments(instruments = []):
    serverConfig = get_server_config()
    instrumentsFilepath = os.path.join(serverConfig['deployDir'], 'instruments.json')
    with open(instrumentsFilepath, 'w') as isdFile:
      json.dump(instruments, isdFile, indent=2, default=str)
    logging.info(f'Instruments: Saved {len(instruments)} instruments to file {instrumentsFilepath}')
    # Update last save timestamp
    Instruments.updateLastSavedTimestamp()

  @staticmethod
  def fetchInstrumentsFromServer(retry=0):
    instrumentsList = []
    try:
      # Used QB Zerodha credential to get the broker handle
      QBZerodhaLogin.get_instance().init_login()
      brokerHandle = QBZerodhaLogin.get_instance().get_broker_handle()
      logging.info('Going to fetch instruments from server...')
      instrumentsList = brokerHandle.instruments('NSE')
      instrumentsListFnO = brokerHandle.instruments('NFO')
      # Add FnO instrument list to the main list
      instrumentsList.extend(instrumentsListFnO)
      logging.info(f'Fetched {len(instrumentsList)} instruments from server.')
    except Exception as e:
      logging.exception(f"Exception while fetching instruments from server {e}")
      if retry != 3:
        sleep(1)
        return Instruments.fetchInstrumentsFromServer(retry=retry+1)
    return instrumentsList

  @staticmethod
  def fetchInstruments():
    if Instruments.instrumentsList:
      return Instruments.instrumentsList

    instrumentsList = []
    # Instruments.loadInstruments()
    if len(instrumentsList) == 0 or Instruments.shouldFetchFromServer() == True:
      instrumentsList = Instruments.fetchInstrumentsFromServer()
      # Save instruments to file locally
      # if len(instrumentsList) > 0:
      #   Instruments.saveInstruments(instrumentsList)

    if len(instrumentsList) == 0:
      logging.error("Could not fetch/load instruments data. Hence exiting the app.")
      exit(-2)
    
    Instruments.symbolToInstrumentMap = {}
    Instruments.tokenToInstrumentMap = {}
    for isd in instrumentsList:
      tradingsymbol = isd['tradingsymbol']
      instrumentToken = isd['instrument_token']
      # logging.info('%s = %d', tradingsymbol, instrumentToken)
      Instruments.symbolToInstrumentMap[tradingsymbol] = isd
      Instruments.tokenToInstrumentMap[instrumentToken] = isd
    
    logging.info(f'Fetching instruments done. Instruments count = {len(instrumentsList)}')
    Instruments.instrumentsList = instrumentsList # assign the list to static variable
    return instrumentsList

  @staticmethod
  def getInstrumentDataBySymbol(tradingsymbol):
    return Instruments.symbolToInstrumentMap[tradingsymbol]

  @staticmethod
  def getInstrumentDataByToken(instrumentToken):
    return Instruments.tokenToInstrumentMap[instrumentToken]
    