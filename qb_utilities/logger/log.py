import threading
from qb_utilities.config.config import VisenDatabaseConfig
from qb_utilities.model.db_connector import DBConnector
from datetime import datetime
from qb_utilities.redis.redis_stream import RedisStream
import logging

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
        self.redis_stream = RedisStream()   

    def _safe_dict(self, data: dict) -> dict:
        return {k: ("" if v is None else str(v)) for k, v in data.items()}


    def _write_log(self, log_level, module_name, description, user_id=None, strategy_id=None):
        """Insert log into PostgreSQL database."""
        created_time = datetime.now().isoformat()
        print(created_time)
        if not log_level or not description or not created_time:
            print(f"Warning: In __write_log - Invalid parameters - description={description}, created_time={created_time}")
            return None
        logging.info(f"Writing log to DB - {log_level}, {module_name}, {description}, {user_id}, {strategy_id}")        

        
        try:
            # query = "SELECT write_log_to_db(%s, %s, %s, %s, %s, %s, %s, %s)"
            query = "SELECT write_log_to_db(%s::TEXT, %s::TEXT, %s::TEXT, %s::TEXT, %s::VARCHAR, %s::VARCHAR)"
            data = (created_time, log_level, module_name, description, user_id, strategy_id)
            # Ensure thread safety with lock
            self.db_lock.acquire()
            DBConnector.execute_query(query, data, config=VisenDatabaseConfig)
            return True
        
        except Exception as ex:
            print(f"Exception: Unexpected Error in __write_log - {ex}")
        
        finally:
            # Ensure lock is always released, even if an error occurs
            self.db_lock.release()


    def _log(self, level, module_name, description, user_id=None, strategy_id=None):
        
        self.redis_stream.redis_logs_xadd({
            k: ("" if v is None else str(v)) for k, v in {
                "log_level": level,
                "module_name": module_name,
                "description": description,
                "user_id": user_id,
                "strategy_id": strategy_id,
            }.items()
        })
        created_time = datetime.now().isoformat()
        print(f"[{created_time}] [{level}] [{module_name}] {description}")


    def critical(self, module_name, description, user_id=None, strategy_id=None):
        self._log("CRITICAL", module_name, description, user_id, strategy_id)

    def error(self, module_name, description, user_id=None, strategy_id=None):
        self._log("ERROR", module_name, description, user_id, strategy_id)

    def warning(self, module_name, description, user_id=None, strategy_id=None):
        self._log("WARNING", module_name, description, user_id, strategy_id)

    def info(self, module_name, description, user_id=None, strategy_id=None):
        self._log("INFO", module_name, description, user_id, strategy_id)

    def debug(self, module_name, description, user_id=None, strategy_id=None):
        self._log("DEBUG", module_name, description, user_id, strategy_id)


