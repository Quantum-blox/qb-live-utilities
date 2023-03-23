import threading
from vqt_utils.constants import Market
import schedule
from time import sleep
from datetime import datetime, time
from vqt_utils.logger.logger import logging

class ScheduleJobs:

    def __init__(self, on_market_ready=None, on_market_open=None, on_market_close=None, on_post_market_close=None) -> None:
        """Initiate the schedule jobs

        Args:
            on_market_ready (function, optional): Market ready handler. Defaults to None.
            on_market_open (function, optional): Market open handler. Defaults to None.
            on_market_close (function, optional): Market close handler. Defaults to None.
            on_post_market_close (function, optional): Market post close handler. Defaults to None.
        """
        self.on_market_open = on_market_open
        self.on_market_close = on_market_close
        self.on_market_ready = on_market_ready
        self.on_post_market_close = on_post_market_close
        self.__is_start = False
        schedule.every().monday.tuesday.wednesday.thursday.friday.at(Market.MARKET_READY_TIME).do(self.handle_market_ready)
        schedule.every().monday.tuesday.wednesday.thursday.friday.at(Market.MARKET_POST_CLOSE_TIME).do(self.handle_post_market_close)
        schedule.every().monday.tuesday.wednesday.thursday.friday.at(Market.MARKET_START_TIME).do(self.handle_market_open)
        schedule.every().monday.tuesday.wednesday.thursday.friday.at(Market.MARKET_CLOSE_TIME).do(self.handle_market_close)

    def handle_market_ready(self):
        if self.is_today_holiday():
            logging.info('Today is holiday')
            return

        if self.on_market_ready:
            self.on_market_ready()

    def handle_post_market_close(self):
        if self.is_today_holiday():
            logging.info('Today is holiday')
            return

        if self.on_post_market_close:
            self.on_post_market_close()

    def handle_market_open(self):
        if self.is_today_holiday():
            logging.info('Today is holiday')
            return

        if self.on_market_open:
            self.on_market_open()

    def handle_market_close(self):
        if self.is_today_holiday():
            logging.info('Today is holiday')
            return

        if self.on_market_close:
            self.on_market_close()

    def start_scheduler(self):
        self.__is_start = True
        self.thread = threading.Thread(target=self.__run)
        self.thread.start()
        # self.handle_market_open()
        hr, mn = Market.MARKET_START_TIME.split(':')
        if datetime.now().time() > time(int(hr), int(mn)):
            logging.critical('Market already started')
            # ToDo: Hari What we need to do here
            self.handle_market_open()
            self.handle_market_ready()

    def stop_scheduler(self):
        self.__is_start = False

    def __run(self):
        while self.__is_start:
            schedule.run_pending()
            sleep(1)
    
    def is_today_holiday(self):
        weekno = datetime.today().weekday()
        return False #weekno <= 4