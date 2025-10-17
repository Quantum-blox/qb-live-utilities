import redis
import logging
import json
import io
import re
import pandas as pd
from datetime import datetime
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
            df = pd.DataFrame(instruments)
            df.to_csv("zerodha_instruments.csv", index=False)
            print(f"✅ Zerodha instruments saved to zerodha_instruments.csv")

            for inst in instruments:
                symbol = inst["name"]
                segment = inst.get("segment_type", inst["segment"])
                expiry = str(inst.get("expiry", "NA"))
                instrument_type = inst["instrument_type"]
                if instrument_type in ["FUT", "FUTSTK", "FUTIDX"]:  # FUT has no strike
                    strike_key = instrument_type  # use FUT as strike key
                else:  # Options have strike price
                    raw_strike = float(inst.get("strike", 0))  
                    strike_price = int(raw_strike) if raw_strike.is_integer() else raw_strike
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
                "instrumentType",
                "TickSize",
                "LotSize",
                "expiryDate",
                "strikePrice"
            ]


            df = df[fields]
            instruments_data = json.loads(df.to_json(orient='records'))
            for inst in instruments_data:
                symbol = inst["symbol"]                        
                segment = inst["instrumentType"]                   
                expiry = inst["expiryDate"].split("T")[0]   
                strike_type = inst["tradingSymbol"][-2:] if inst["tradingSymbol"][-2:] in ["CE", "PE"] else inst["tradingSymbol"][-3:]
                if strike_type in ["FUT", "FUTSTK", "FUTIDX"]:  # FUT has no strike
                    strike_key = strike_type  # use FUT as strike key
                else:  # Options have strike price
                    raw_strike = float(inst.get("strikePrice", 0)) 
                    strike_price = int(raw_strike) if raw_strike.is_integer() else raw_strike
                    strike_key = f"{strike_price}{strike_type}"
               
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
    


    ################################# not used currently #####################################
    

    def normalize_segment(z_segment: str, symbol: str):
        """
        Normalize Zerodha segment to Symphony (XTS) segment.
        Handles futures and options for both stock (STK) and index (IDX).
        """
        index_symbols = {"NIFTY", "BANKNIFTY", "FINNIFTY","MIDCPNIFTY","NIFTYNXT50"} 
        if z_segment == "NFO-FUT":
            return "FUTIDX" if symbol in index_symbols else "FUTSTK"
        elif z_segment == "NFO-OPT":
            return "OPTIDX" if symbol in index_symbols else "OPTSTK"
        
        else:
            return z_segment  # fallback for unknown segments


    

    def build_common_virtual_table(self):
        """
        Build a common virtual table between Zerodha and Symphony (XTS) instruments.
        Uses symbol, expiry, strike, and option_type as matching keys.
        For FUT, strike is ignored, only expiry is used.
        """
        print("\nBuilding Common Virtual Mapping Table...")

        self.virtual_table = []  # in-memory list of dicts

        zerodha_symbols = r.smembers("broker:zerodha:symbols")
        zerodha_symbols = [s.decode('utf-8') for s in zerodha_symbols]
        total_count = 0
        match_count = 0

        for symbol in zerodha_symbols:
            zerodha_segments = r.smembers(f"broker:zerodha:symbol:{symbol}:segments")
            zerodha_segments = [s.decode('utf-8') for s in zerodha_segments]

            for z_segment in zerodha_segments:
                s_segment = BrokerInstrumentsParser.normalize_segment(z_segment, symbol)
                expiries = r.smembers(f"broker:zerodha:symbol:{symbol}:segment:{z_segment}:expiries")
                expiries = [s.decode('utf-8') for s in expiries]

                for expiry in expiries:
                    strikes = r.smembers(f"broker:zerodha:symbol:{symbol}:segment:{z_segment}:expiry:{expiry}:strikes")
                    strikes = [s.decode('utf-8') for s in strikes]

                    for strike_key in strikes:
                        total_count += 1
                        # Zerodha Redis key
                        z_key = f"broker:zerodha:symbol:{symbol}:segment:{z_segment}:expiry:{expiry}:strike:{strike_key}"
                        z_data = r.hgetall(z_key)
                        z_data = {k.decode(): v.decode() for k, v in z_data.items()}

                        # Determine if FUT or OPT
                        if strike_key.upper() == "FUT":
                            strike_price = ""
                            option_type = ""
                            s_strike_key = "FUT"
                        else:
                            match = re.match(r"(\d+\.?\d*)([A-Za-z]+)", strike_key)
                            if match:
                                strike_price, option_type = match.groups()
                            else:
                                strike_price = strike_key
                                option_type = ""
                            s_strike_key = f"{strike_price}{option_type}"

                        # Symphony equivalent key
                        s_key = f"broker:symphony:symbol:{symbol}:segment:{s_segment}:expiry:{expiry}:strike:{s_strike_key}"
                        s_data = r.hgetall(s_key)
                        s_data = {k.decode(): v.decode() for k, v in s_data.items()} if s_data else {}
                        
                        # Build virtual table entry
                        if s_data:
                            self.virtual_table.append({
                                "symbol": symbol,
                                "segment": z_segment,
                                "expiry": expiry,
                                "strike_price": strike_price,
                                "option_type": option_type,
                                "zerodha_trading_symbol": z_data.get("tradingsymbol", ""),
                                "zerodha_token": z_data.get("instrument_token", ""),
                                "xts_trading_symbol": s_data.get("tradingSymbol", ""),
                                "xts_token": s_data.get("ExchangeInstrumentID", ""),
                                "tick_data": {}
                            })
                            match_count += 1
                        else:
                            # Also include FUTs even if Symphony data is missing
                            if "FUT" in strike_key.upper():
                                self.virtual_table.append({
                                    "symbol": symbol,
                                    "segment": z_segment,
                                    "expiry": expiry,
                                    "strike_price": strike_price,
                                    "option_type": option_type,
                                    "zerodha_trading_symbol": z_data.get("tradingsymbol", ""),
                                    "zerodha_token": z_data.get("instrument_token", ""),
                                    "xts_trading_symbol": "",
                                    "xts_token": "",
                                    "tick_data": {}
                                })
                                match_count += 1

        print(f"Virtual table built successfully! Matches found: {match_count}/{total_count}")

        if self.virtual_table:
            df = pd.DataFrame(self.virtual_table)
            df.to_csv("virtual_mapping_table.csv", index=False)
            print("Virtual mapping table saved as 'virtual_mapping_table.csv'")

        return self.virtual_table
    

    ################################# not used currently #####################################

    