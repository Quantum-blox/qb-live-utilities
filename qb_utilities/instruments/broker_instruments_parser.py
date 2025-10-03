import redis
import logging
import json
import io
import pandas as pd
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.logger import logging
from qb_utilities.config.config import VisenDatabaseConfig
from typing import List, Dict, Any, Optional

r = redis.Redis(host='localhost',
            port=6379, db=0)
class BrokerInstrumentsParser:
    def __init__(self):
        pass
    
    @staticmethod
    def get_unique_brokerdetails():
        try:
            query = """SELECT get_admin_accounts()"""
            records = DBConnector.execute_query(query, config=VisenDatabaseConfig)
            records = records[0]['get_admin_accounts']

            objs = []
            for record in records:               
                objs.append(record)
            return objs
            
        except Exception as e:
            logging.exception(e)
            return None 

    def store_instruments_hierarchy(self, broker: str, instruments):
        """
        Store instruments in Redis with hierarchical structure
        """
        if broker.lower() == "zerodha":
            print("Storing Zerodha instruments...")
            for inst in instruments:
                symbol = inst["name"]
                segment = inst.get("segment_type", inst["segment"])
                expiry = str(inst.get("expiry", "NA"))
                strike_price = int(float(inst.get("strike", 0)))
                strike_key = f"{strike_price}{inst['instrument_type']}"

                # Add symbol under broker
                r.sadd(f"broker:{broker}:symbols", symbol)

                # Add segment under symbol
                r.sadd(f"broker:{broker}:symbol:{symbol}:segments", segment)

                # Add expiry under symbol segment
                r.sadd(f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiries", expiry)

                # Add strike under expiry
                r.sadd(
                    f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strikes",
                    strike_key
                )

                # Save metadata for strike as HASH
                strike_hash_key = (
                    f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strike:{strike_key}"
                )
                metadata = {k: str(v) for k, v in inst.items()}
                r.hset(strike_hash_key, mapping=metadata)

                # Map instrument_token → Redis hash key 
                r.set(f"instrument_token:{inst['instrument_token']}", strike_hash_key)

            print(f"Instruments stored in Redis for broker={broker}")

        elif broker.lower() == "symphony":
            print("Storing Symphony instruments...")

            if isinstance(instruments, dict) and "result" in instruments:
                csv_data = instruments["result"]
            elif isinstance(instruments, str):
                csv_data = instruments
            else:
                raise ValueError("Unexpected format from get_master")
            
            columns = [
                    "ExchangeSegment", "ExchangeInstrumentID", "instrumentTypeID", "symbol", "tradingSymbol",
                    "instrumentType", "segment", "InstrumentID", "highPrice", 
                    "lowPrice", "FreezeQty", "TickSize", "LotSize", "Multiplier", "UnderlyingInstrumentId", "UnderlyingIndexName",
                    "expiryDate", "strikePrice", "optionTypeID", "optionName", "PriceNumerator", "PriceDenominator","FullTradingSymbol"
                ]
            # df = pd.read_csv(io.StringIO(csv_data), sep="|", names=columns)
            # # Save DataFrame to CSV
            # df.to_csv("symphony_instruments.csv", index=False)

            # print("CSV saved as symphony_instruments.csv")
            lines = csv_data.strip().split("\n")
            corrected_lines = []

            for line in lines:
                parts = line.split("|")
                if len(parts) == 21:
                    parts.insert(17, '')  # strikePrice
                    parts.insert(18, '')  # optionTypeID
                if len(parts) < len(columns):
                    parts += [''] * (len(columns) - len(parts))
                corrected_lines.append("|".join(parts))

            corrected_csv = "\n".join(corrected_lines)

            df = pd.read_csv(io.StringIO(corrected_csv), sep="|", names=columns, keep_default_na=False)
            df.to_csv("symphony_instruments.csv", index=False)
            
            fields = [
                "ExchangeSegment",
                "ExchangeInstrumentID",
                "symbol",
                "tradingSymbol",
                "segment",
                "TickSize",
                "LotSize",
                "expiryDate",
                "strikePrice"
            ]


            df = df[fields]
            instruments_data = json.loads(df.to_json(orient='records'))
            for inst in instruments_data:
                symbol = inst["symbol"]                        
                segment = inst["segment"]                   
                expiry = inst["expiryDate"].split("T")[0]   
                strike_price = inst["strikePrice"]
                strike_type = inst["tradingSymbol"][-2:] if inst["tradingSymbol"][-2:] in ["CE", "PE"] else inst["tradingSymbol"][-3:]
                strike_key = f"{strike_price}{strike_type}"  
                # if symbol == 'NIFTY':
                #     print(f"Processing: {symbol}, {segment}, {expiry}, {strike_key}") 
                # Add symbol under broker
                r.sadd(f"broker:{broker}:symbols", symbol)
                # Add segment under symbol
                r.sadd(f"broker:{broker}:symbol:{symbol}:segments", segment)
                # Add expiry under symbol segment
                r.sadd(f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiries", expiry)
                # Add strike under expiry
                r.sadd(f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strikes", strike_key)
                
                # Save metadata for strike as HASH
                strike_hash_key = f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strike:{strike_key}"
                metadata = {k: str(v) for k, v in inst.items() if k in columns}
                r.hset(strike_hash_key, mapping=metadata)
                # Map instrument_token → Redis hash key
                r.set(f"instrument_token:{inst['ExchangeInstrumentID']}", strike_hash_key)
            print(f"Instruments stored in Redis for broker={broker}")

            

    def get_symbols(broker: str) -> List[str]:
        return [s.decode() for s in r.smembers(f"broker:{broker}:symbols")]

    def get_segments(broker: str, symbol: str) -> List[str]:
        return [s.decode() for s in r.smembers(f"broker:{broker}:symbol:{symbol}:segments")]

    def get_expiries(broker: str, symbol: str, segment: str) -> List[str]:
        return [e.decode() for e in r.smembers(f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiries")]

    def get_strikes(broker: str, symbol: str, segment: str, expiry: str) -> List[str]:
        strikes_key = f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strikes"
        return [s.decode() for s in r.smembers(strikes_key)]

    def get_metadata(broker: str, symbol: str, segment: str, expiry: str, strike: str) -> Optional[Dict[str, str]]:
        strike_hash_key = f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strike:{strike}"
        metadata = r.hgetall(strike_hash_key)
        if not metadata:
            return None
        return {k.decode(): v.decode() for k, v in metadata.items()}
    
    def get_symbol_instrument_token(broker: str, symbol: str, segment: str, expiry: str, strike: str) -> Optional[str]:
        strike_hash_key = f"broker:{broker}:symbol:{symbol}:segment:{segment}:expiry:{expiry}:strike:{strike}"
        if broker.lower() == "zerodha":
            token = r.hget(strike_hash_key, "instrument_token")
            tradingsymbol = r.hget(strike_hash_key, "tradingsymbol")

        elif broker.lower() == "symphony":
            token = r.hget(strike_hash_key, "ExchangeInstrumentID")
            tradingsymbol = r.hget(strike_hash_key, "tradingSymbol") 
        if token is None or tradingsymbol is None:
            return None
        return token.decode(), tradingsymbol.decode()
    
    
    

    def get_metadata_by_token(token: str) -> Optional[Dict[str, str]]:
        strike_hash_key = r.get(f"instrument_token:{token}")
        if not strike_hash_key:
            return None
        strike_hash_key = strike_hash_key.decode()
        metadata = r.hgetall(strike_hash_key)
        return {k.decode(): v.decode() for k, v in metadata.items()} if metadata else None
