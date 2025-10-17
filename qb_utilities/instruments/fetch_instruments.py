import logging
from kiteconnect import KiteConnect
from qb_utilities.instruments.xts_client.Connect import XTSConnect
from qb_utilities.instruments.broker_instruments_parser import BrokerInstrumentsParser


class Fetch_Instruments:
    def __init__(self):
        self.ins=BrokerInstrumentsParser()

    def fetch_instruments_from_Zerodha(self,api_key: str, access_token: str):
        try:
            kite = KiteConnect(api_key=api_key)
            kite.set_access_token(access_token)

            print("Fetching NFO instruments from server...")
            data = kite.instruments('NFO')
            print(f"Total instruments fetched: {len(data)}")
            self.ins.store_instruments_hierarchy('zerodha', data)

        except Exception as e:
            logging.exception(f"Error fetching instruments from Zerodha for broker : {e}")

    def fetch_instruments_from_Symphony(self, api_key: str, secret_key: str):
        try:
            xts = XTSConnect(api_key, secret_key, source="WEBAPI")
            login = xts.marketdata_login()
            print("Login Response:", login)
            data = xts.get_master(["NSEFO"])
            self.ins.store_instruments_hierarchy('symphony', data)
        
        except Exception as e:
            logging.exception(f"Error fetching instruments from Symphony for broker : {e}")

    def get_virtual_table(self):
        virtual_table=self.ins.build_common_virtual_table()
        return virtual_table

