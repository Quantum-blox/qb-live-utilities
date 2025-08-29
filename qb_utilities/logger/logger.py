import logging
from datetime import datetime
import os
# Change the kafka log level
# 
logging.getLogger('kafka').setLevel(logging.WARNING)
logging.getLogger('aiokafka').setLevel(logging.WARNING)
logging.getLogger('kiteconnect').setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
for key in logging.Logger.manager.loggerDict:
    print(key)
# from utils.logger import 
class log():
    
    logger: logging.Logger = None
    
    @staticmethod
    def init_logger(app):
        

        # Changed the log level to 4 character 
        logging.addLevelName(logging.CRITICAL, 'CRTCL')
        logging.addLevelName(logging.WARNING, 'WARN')

        # Create the logs folder
        if not os.path.isdir("logs"):
            os.makedirs("logs")

        file_formatter = logging.Formatter(
            f'%(asctime)s: [{app}] : %(levelname)5s : %(filename)20s :%(lineno)3s:%(funcName)20s() : str(%(message)s)',  "%Y-%m-%d %H:%M:%S.%f")

        log_filename = f"logs/qb.{app}.log.{datetime.now().strftime('%y-%m-%d-%H:%M:%S')}"

        file_handler = logging.FileHandler(log_filename)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_formatter)

        console_formatter = logging.Formatter(
            f'%(asctime)s.%(msecs)03d: %(levelname)5s : [{app}] %(filename)20s:%(lineno)3s:%(funcName)20s() : %(message)s', "%Y-%m-%d %H:%M:%S")

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(console_formatter)
        
        log.logger = logging.getLogger()
        
        log.logger.addHandler(file_handler)
        log.logger.addHandler(console_handler)
        log.logger.setLevel(logging.DEBUG)
        
        logging.getLogger('kafka').setLevel(logging.WARNING)
        logging.getLogger('kiteconnect').setLevel(logging.WARNING)
        logging.getLogger("requests").setLevel(logging.WARNING)
        logging.getLogger("urllib3").setLevel(logging.WARNING)
        logging.getLogger("filelock").setLevel(logging.WARNING)

    @staticmethod
    def get_logger():
        return log.logger
    
    
