import threading
from qb_utilities.config.config import VisenDatabaseConfig
from qb_utilities.model.db_connector import DBConnector
from datetime import datetime

class Logger:
    _instance = None
    _lock = threading.Lock()  # Lock for Singleton creation

    def __new__(cls):
        """Ensure only one instance is created."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:  # Double-check for thread safety
                    cls._instance = super(Logger, cls).__new__(cls)
                    cls._instance._initialize()  # Ensure initialization
        return cls._instance

    
    def _initialize(self):
        """Initialize the logger"""
        self.db_lock = threading.Lock()  # Lock for thread-safe DB writes


    def __write_log(self, log_level, module_name, description, user_id=None, trade_id=None, strategy_id=None, order_id = None):
        """Insert log into PostgreSQL database."""
        created_time = datetime.now().isoformat()
        print(created_time)
        if not log_level or not description or not created_time:
            print(f"Warning: In __write_log - Invalid parameters - description={description}, created_time={created_time}")
            return None
        
        try:
            # query = "SELECT write_log_to_db(%s, %s, %s, %s, %s, %s, %s, %s)"
            query = "SELECT write_log_to_db(%s::TEXT, %s::TEXT, %s::TEXT, %s::TEXT, %s::VARCHAR, %s::VARCHAR, %s::UUID, %s::VARCHAR)"
            data = (created_time, log_level, module_name, description, user_id, strategy_id, trade_id, order_id)
            # Ensure thread safety with lock
            self.db_lock.acquire()
            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            return True
        
        except Exception as ex:
            print(f"Exception: Unexpected Error in __write_log - {ex}")
        
        finally:
            # Ensure lock is always released, even if an error occurs
            self.db_lock.release()


    def info(self, module_name, description, user_id=None, strategy_id=None, trade_id=None, order_id=None):
        self.__write_log("INFO", module_name, description, user_id, strategy_id, trade_id, order_id)

    def warning(self, module_name, description, user_id=None, strategy_id=None, trade_id=None, order_id=None):
        self.__write_log("WARNING", module_name, description, user_id, strategy_id, trade_id, order_id)

    def error(self, module_name, description, user_id=None, strategy_id=None, trade_id=None, order_id=None):
        self.__write_log("ERROR", module_name, description, user_id, strategy_id, trade_id, order_id)
