import math
import uuid
import time

import calendar
from datetime import datetime, timedelta
from qb_utilities.logger import logging
# from qb_utilities.config.config import getHolidays
from qb_utilities.constants.Direction import Direction
from qb_utilities.constants.TradeState import TradeState
from qb_utilities.model.db_connector import DBConnector
from qb_utilities.constants.OptionLegExecutorConstants import INDICES



class Utils:
    dateFormat = "%Y-%m-%d"
    timeFormat = "%H:%M:%S"
    dateTimeFormat = "%Y-%m-%d %H:%M:%S"

    # (0- Monday, 1- Tuesday, ... 6- Sunday)

    NIFTY_EXPIRY_WEEKDAY = 3  # (Thursday)
    BANKNIFTY_EXPIRY_WEEKDAY = 2  # (Thursday)
    FINNIFTY_EXPIRY_WEEKDAY = 0  # (Monday)

    @staticmethod
    def round_off_price(price):  # Round off to 2 decimal places
        return round(price, 2)

    @staticmethod
    def roundToNSEPrice(price):
        x = round(price, 2) * 20
        y = math.ceil(x)
        return y / 20

    @staticmethod
    def get_stoploss_price(entry, R, direction):
        return (entry + R) if direction == Direction.SHORT else (entry - R)

    @staticmethod
    def isMarketOpen():
        if Utils.isTodayHoliday():
            return False
        now = datetime.now()
        marketStartTime = Utils.getMarketStartTime()
        marketEndTime = Utils.getMarketEndTime()
        return now >= marketStartTime and now <= marketEndTime

    @staticmethod
    def isMarketClosedForTheDay():
        # This method returns true if the current time is > marketEndTime
        # Please note this will not return true if current time is < marketStartTime on a trading day
        if Utils.isTodayHoliday():
            return True
        now = datetime.now()
        marketEndTime = Utils.getMarketEndTime()
        return now > marketEndTime

    @staticmethod
    def waitTillMarketOpens(context):
        nowEpoch = Utils.getEpoch(datetime.now())
        marketStartTimeEpoch = Utils.getEpoch(Utils.getMarketStartTime())
        waitSeconds = marketStartTimeEpoch - nowEpoch
        if waitSeconds > 0:
            logging.info(
                f"{context}: Waiting for {waitSeconds} seconds till market opens...")
            time.sleep(waitSeconds)

    @staticmethod
    def getEpoch(datetimeObj=None):
        # This method converts given datetimeObj to epoch seconds
        if datetimeObj == None:
            datetimeObj = datetime.now()
        epochSeconds = datetime.timestamp(datetimeObj)
        return int(epochSeconds)  # converting double to long

    @staticmethod
    def getMarketStartTime(dateTimeObj=None):
        return Utils.getTimeOfDay(9, 15, 0, dateTimeObj)

    @staticmethod
    def getMarketEndTime(dateTimeObj=None):
        return Utils.getTimeOfDay(15, 30, 0, dateTimeObj)

    @staticmethod
    def getTimeOfDay(hours, minutes, seconds, dateTimeObj=None):
        if dateTimeObj == None:
            dateTimeObj = datetime.now()
        dateTimeObj = dateTimeObj.replace(
            hour=hours, minute=minutes, second=seconds, microsecond=0)
        return dateTimeObj

    @staticmethod
    def getTimeOfToDay(hours, minutes, seconds):
        return Utils.getTimeOfDay(hours, minutes, seconds, datetime.now())

    @staticmethod
    def getTodayDateStr():
        return Utils.convertToDateStr(datetime.now())

    @staticmethod
    def convertToDateStr(datetimeObj):
        return datetimeObj.strftime(Utils.dateFormat)

    @staticmethod
    def isHoliday(datetimeObj):
        query = """SELECT holiday_date FROM holidays"""
        # Fetch all holiday dates from the database
        results = DBConnector.fetchall(query)
        # Convert results to a list of formatted strings
        holiday_list = [row.get('holiday_date').strftime(
            '%Y-%m-%d %H:%M:%S') for row in results]
        dayOfWeek = calendar.day_name[datetimeObj.weekday()]
        if (str(datetimeObj) in holiday_list) or (dayOfWeek == 'Saturday') or (dayOfWeek == 'Sunday'):
            return True
        return False
        # holiday_list=['2024-08-15 00:00:00']
        # print("holiday check date :",datetimeObj)
        # dayOfWeek = calendar.day_name[datetimeObj.weekday()]
        # if (str(datetimeObj) in holiday_list) or (dayOfWeek == 'Saturday' or dayOfWeek == 'Sunday'):
        #     return True
        # return False
        '''
      dayOfWeek = calendar.day_name[datetimeObj.weekday()]
      if dayOfWeek == 'Saturday' or dayOfWeek == 'Sunday':
        return True

      dateStr = Utils.convertToDateStr(datetimeObj)
      holidays = getHolidays()
      if (dateStr in holidays):
        return True
      else:
        return False
    '''

    @staticmethod
    def isTodayHoliday():
        return Utils.isHoliday(datetime.now())

    @staticmethod
    def generateTradeID():
        return str(uuid.uuid4())

    @staticmethod
    def calculateTradePnl(trade):
        if trade.trade_state == TradeState.ACTIVE:
            if trade.cmp > 0:
                if trade.direction == Direction.LONG:
                    trade.pnl = Utils.round_off_price(
                        trade.filled_qty * (trade.cmp - trade.entry))
                else:
                    trade.pnl = Utils.round_off_price(
                        trade.filled_qty * (trade.entry - trade.cmp))
        else:
            if trade.exit > 0:
                if trade.direction == Direction.LONG:
                    trade.pnl = Utils.round_off_price(
                        trade.filled_qty * (trade.exit - trade.entry))
                else:
                    trade.pnl = Utils.round_off_price(
                        trade.filled_qty * (trade.entry - trade.exit))
        tradeValue = trade.entry * trade.filled_qty
        if tradeValue > 0:
            trade.pnl_percentage = Utils.round_off_price(
                trade.pnl * 100 / tradeValue)
        return trade

    # TODO: Sai to write a function by understanding instrument token of zerodha and create a spot symbol for the indices
    @staticmethod
    def prepareSpotSymbol(inputSymbol):
        pass

    @staticmethod
    def prepareMonthlyExpiryFuturesSymbol(inputSymbol):
        expiryDateTime = Utils.getMonthlyExpiryDayDate(inputSymbol)
        expiryDateMarketEndTime = Utils.getMarketEndTime(expiryDateTime)
        now = datetime.now()
        if now > expiryDateMarketEndTime:
            # increasing today date by 20 days to get some day in next month passing to getMonthlyExpiryDayDate()
            expiryDateTime = Utils.getMonthlyExpiryDayDate(
                now + timedelta(days=20))
        year2Digits = str(expiryDateTime.year)[2:]
        monthShort = calendar.month_name[expiryDateTime.month].upper()[0:3]
        futureSymbol = inputSymbol + year2Digits + monthShort + 'FUT'
        logging.info(
            f'prepareMonthlyExpiryFuturesSymbol[{inputSymbol}] = {futureSymbol}')
        return futureSymbol

    @staticmethod
    def prepareWeeklyOptionsSymbol(inputSymbol, strike, option_type, numWeeksPlus=0):
        expiryDateTime = Utils.getWeeklyExpiryDayDate(inputSymbol)
        todayMarketStartTime = Utils.getMarketStartTime()
        expiryDayMarketEndTime = Utils.getMarketEndTime(expiryDateTime)
        if numWeeksPlus > 0:
            expiryDateTime = expiryDateTime + timedelta(days=numWeeksPlus * 7)
            expiryDateTime = Utils.getWeeklyExpiryDayDate(
                inputSymbol, expiryDateTime)
        if todayMarketStartTime > expiryDayMarketEndTime:
            expiryDateTime = expiryDateTime + timedelta(days=6)
            expiryDateTime = Utils.getWeeklyExpiryDayDate(
                inputSymbol, expiryDateTime)
        # Check if monthly and weekly expiry same
        expiryDateTimeMonthly = Utils.getMonthlyExpiryDayDate(inputSymbol)
        weekAndMonthExpriySame = False
        logging.info(
            f'checking Weekly{expiryDateTime} and Monthly{expiryDateTimeMonthly} expiry is same')
        if expiryDateTime == expiryDateTimeMonthly:
            weekAndMonthExpriySame = True
            logging.info(
                f'Weekly and Monthly expiry is same for {expiryDateTime}')
        year2Digits = str(expiryDateTime.year)[2:]
        optionSymbol = None
        if weekAndMonthExpriySame == True:
            monthShort = calendar.month_name[expiryDateTime.month].upper()[0:3]
            optionSymbol = inputSymbol + \
                str(year2Digits) + monthShort + \
                str(strike) + option_type.upper()
        else:
            m = expiryDateTime.month
            d = expiryDateTime.day
            mStr = str(m)
            if m == 10:
                mStr = "O"
            elif m == 11:
                mStr = "N"
            elif m == 12:
                mStr = "D"
            dStr = ("0" + str(d)) if d < 10 else str(d)
            optionSymbol = inputSymbol + \
                str(year2Digits) + mStr + dStr + \
                str(strike) + option_type.upper()
        logging.info(
            f'prepareWeeklyOptionsSymbol[{inputSymbol}, {strike}, {option_type}, {numWeeksPlus}] = {optionSymbol}')
        return optionSymbol
    
    @staticmethod
    def prepareNextWeeklyOptionsSymbol(inputSymbol, strike, option_type, numWeeksPlus=0):
        expiryDateTime = Utils.getNextWeeklyExpiryDayDate(inputSymbol)
        expiryDateTimeMonthly = Utils.getMonthlyExpiryDayDate(inputSymbol)
        weekAndMonthExpriySame = False
        logging.info(
            f'checking Weekly{expiryDateTime} and Monthly{expiryDateTimeMonthly} expiry is same')
        if expiryDateTime == expiryDateTimeMonthly:
            weekAndMonthExpriySame = True
            logging.info(
                f'Weekly and Monthly expiry is same for {expiryDateTime}')
        year2Digits = str(expiryDateTime.year)[2:]
        optionSymbol = None
        if weekAndMonthExpriySame == True:
            monthShort = calendar.month_name[expiryDateTime.month].upper()[0:3]
            optionSymbol = inputSymbol + \
                str(year2Digits) + monthShort + \
                str(strike) + option_type.upper()
        else:
            m = expiryDateTime.month
            d = expiryDateTime.day
            mStr = str(m)
            if m == 10:
                mStr = "O"
            elif m == 11:
                mStr = "N"
            elif m == 12:
                mStr = "D"
            dStr = ("0" + str(d)) if d < 10 else str(d)
            optionSymbol = inputSymbol + \
                str(year2Digits) + mStr + dStr + \
                str(strike) + option_type.upper()
        logging.info(
            f'prepareWeeklyOptionsSymbol[{inputSymbol}, {strike}, {option_type}, {numWeeksPlus}] = {optionSymbol}')
        return optionSymbol
    
    @staticmethod
    def prepareMonthlyOptionsSymbol(inputSymbol, strike, option_type):
        expiryDateTime = Utils.getMonthlyExpiryDayDate(inputSymbol)
        todayMarketStartTime = Utils.getMarketStartTime()
        expiryDayMarketEndTime = Utils.getMarketEndTime(expiryDateTime)
        now = datetime.now()
        if now > expiryDayMarketEndTime:
            # increasing today date by 20 days to get some day in next month passing to getMonthlyExpiryDayDate()
            expiryDateTime = Utils.getMonthlyExpiryDayDate(
                now + timedelta(days=20))
        year2Digits = str(expiryDateTime.year)[2:]
        monthShort = calendar.month_name[expiryDateTime.month].upper()[0:3]
        optionSymbol = inputSymbol + \
            str(year2Digits) + monthShort + \
            str(strike) + option_type.upper()
        logging.info(
            f'prepareMonthlyOptionsSymbol[{inputSymbol}, {strike}, {option_type}] = {optionSymbol}')
        return optionSymbol
    
    def prepareNextMonthlyOptionsSymbol(inputSymbol, strike, option_type):
        expiryDateTime = Utils.getNextMonthlyExpiryDayDate(inputSymbol)
        year2Digits = str(expiryDateTime.year)[2:]
        monthShort = calendar.month_name[expiryDateTime.month].upper()[0:3]
        optionSymbol = inputSymbol + \
            str(year2Digits) + monthShort + \
            str(strike) + option_type.upper()
        logging.info(
            f'prepareMonthlyOptionsSymbol[{inputSymbol}, {strike}, {option_type}] = {optionSymbol}')
        return optionSymbol


    @staticmethod
    def getMonthlyExpiryDayDate(inputSymbol=None, datetimeObj=None):
        if datetimeObj == None:
            datetimeObj = datetime.now()
        year = datetimeObj.year
        month = datetimeObj.month
        # 2nd entry is the last day of the month
        lastDay = calendar.monthrange(year, month)[1]
        datetimeExpiryDay = datetime(year, month, lastDay)
        logging.info(f'datetimeExpiryDay {datetimeExpiryDay}')
        while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[3]:
            datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)
            logging.info(
                f'datetimeExpiryDay1 {datetimeExpiryDay}{datetimeObj}')

            # Check if datetimeExpiryDay is already completed
            if datetimeExpiryDay.date() < datetimeObj.date():
                # Move to the next month
                next_month = month + 1 if month < 12 else 1
                next_year = year if month < 12 else year + 1
                lastDay_next_month = calendar.monthrange(
                    next_year, next_month)[1]
                datetimeExpiryDay = datetime(
                    next_year, next_month, lastDay_next_month)

                # Find the last Thursday of the next month
                while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[3]:
                    datetimeExpiryDay = datetimeExpiryDay - \
                                        timedelta(days=1)
                logging.info(
                    f'Adjusted to last Thursday of next month: {datetimeExpiryDay}')

        # if inputSymbol == 'NIFTY':
        #     while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[3]:
        #         datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)
        #         logging.info(
        #             f'datetimeExpiryDay1 {datetimeExpiryDay}{datetimeObj}')
        #
        #         # Check if datetimeExpiryDay is already completed
        #         if datetimeExpiryDay.date() < datetimeObj.date():
        #             # Move to the next month
        #             next_month = month + 1 if month < 12 else 1
        #             next_year = year if month < 12 else year + 1
        #             lastDay_next_month = calendar.monthrange(
        #                 next_year, next_month)[1]
        #             datetimeExpiryDay = datetime(
        #                 next_year, next_month, lastDay_next_month)
        #
        #             # Find the last Thursday of the next month
        #             while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[3]:
        #                 datetimeExpiryDay = datetimeExpiryDay - \
        #                     timedelta(days=1)
        #             logging.info(
        #                 f'Adjusted to last Thursday of next month: {datetimeExpiryDay}')

        # if inputSymbol == 'BANKNIFTY':
        #     while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[2]:
        #         datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)
        #         logging.info(
        #             f'datetimeExpiryDay1 {datetimeExpiryDay}{datetimeObj}')
        #
        #         # Check if datetimeExpiryDay is already completed
        #         if datetimeExpiryDay.date() < datetimeObj.date():
        #             # Move to the next month
        #             next_month = month + 1 if month < 12 else 1
        #             next_year = year if month < 12 else year + 1
        #             lastDay_next_month = calendar.monthrange(
        #                 next_year, next_month)[1]
        #             datetimeExpiryDay = datetime(
        #                 next_year, next_month, lastDay_next_month)
        #
        #             # Find the last Thursday of the next month
        #             while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[2]:
        #                 datetimeExpiryDay = datetimeExpiryDay - \
        #                     timedelta(days=1)
        #             logging.info(
        #                 f'Adjusted to last Wednesday of next month: {datetimeExpiryDay}')

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        while Utils.isHoliday(datetimeExpiryDay) == True:
            datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)
            logging.info(f'datetimeExpiryDay2 {datetimeExpiryDay}')

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        return datetimeExpiryDay
    
    def getNextMonthlyExpiryDayDate(inputSymbol=None, datetimeObj=None):
        if datetimeObj == None:
            datetimeObj = datetime.now()
        # Move to the next month
        month = datetimeObj.month
        year = datetimeObj.year
        next_month = month + 1 if month < 12 else 1
        next_year = year if month < 12 else year + 1
        lastDay_next_month = calendar.monthrange(
            next_year, next_month)[1]
        datetimeExpiryDay = datetime(
            next_year, next_month, lastDay_next_month)

        # Find the last Thursday of the next month
        while calendar.day_name[datetimeExpiryDay.weekday()] != calendar.day_name[1]:
            datetimeExpiryDay = datetimeExpiryDay - \
                                timedelta(days=1)
            logging.info(
                f'Adjusted to last Thursday of next month: {datetimeExpiryDay}')

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        while Utils.isHoliday(datetimeExpiryDay) == True:
            datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)
            logging.info(f'datetimeExpiryDay2 {datetimeExpiryDay}')

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        return datetimeExpiryDay

    @staticmethod
    def getWeeklyExpiryDayDate(input_symbol, dateTimeObj=None) -> datetime:
        if dateTimeObj == None:
            dateTimeObj = datetime.now()
        daysToAdd = 0

        # Check if it's the last week of the month
        # is_last_week = (dateTimeObj + timedelta(days=7)).month != dateTimeObj.month
        # Check if it's the last week of the month
        # is_last_week = (dateTimeObj + timedelta(days=7)).month != dateTimeObj.month and dateTimeObj.month == (dateTimeObj + timedelta(days=7)).month

        if input_symbol == 'NIFTY':
            expiry_day = Utils.NIFTY_EXPIRY_WEEKDAY
        elif input_symbol == 'BANKNIFTY':
            expiry_day = Utils.BANKNIFTY_EXPIRY_WEEKDAY
            # if is_last_week:
            #     expiry_day = 3  # Thursday
        elif input_symbol == 'FINNIFTY':
            expiry_day = Utils.FINNIFTY_EXPIRY_WEEKDAY

        if dateTimeObj.weekday() > expiry_day:
            daysToAdd = -1 * (dateTimeObj.weekday() - expiry_day) + 7
        else:
            daysToAdd = expiry_day - dateTimeObj.weekday()
        datetimeExpiryDay = dateTimeObj + timedelta(days=daysToAdd)

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        while Utils.isHoliday(datetimeExpiryDay) == True:
            datetimeExpiryDay = datetimeExpiryDay - timedelta(days=1)

        datetimeExpiryDay = Utils.getTimeOfDay(0, 0, 0, datetimeExpiryDay)
        return datetimeExpiryDay
    
    @staticmethod
    def getNextWeeklyExpiryDayDate(input_symbol, dateTimeObj=None) -> datetime:
        if dateTimeObj is None:
            dateTimeObj = datetime.now()

        if input_symbol == 'NIFTY':
            expiry_day = Utils.NIFTY_EXPIRY_WEEKDAY  
        elif input_symbol == 'BANKNIFTY':
            expiry_day = Utils.BANKNIFTY_EXPIRY_WEEKDAY
        elif input_symbol == 'FINNIFTY':
            expiry_day = Utils.FINNIFTY_EXPIRY_WEEKDAY
        else:
            raise ValueError(f"Unsupported symbol: {input_symbol}")

        # Move to next week's expiry day
        current_weekday = dateTimeObj.weekday()
        days_until_next_expiry = ((expiry_day - current_weekday + 7) % 7) + 7
        expiry_date = dateTimeObj + timedelta(days=days_until_next_expiry)

        expiry_date = Utils.getTimeOfDay(0, 0, 0, expiry_date)

        # Check if it's a holiday, fallback to previous working day if needed
        while Utils.isHoliday(expiry_date):
            expiry_date -= timedelta(days=1)
            expiry_date = Utils.getTimeOfDay(0, 0, 0, expiry_date)

        return expiry_date

    


    @staticmethod
    def isTodayWeeklyExpiryDay():
        expiryDate = Utils.getWeeklyExpiryDayDate()
        todayDate = Utils.getTimeOfToDay(0, 0, 0)
        if expiryDate == todayDate:
            return True
        return False

    @staticmethod
    def isTodayOneDayBeforeWeeklyExpiryDay():
        expiryDate = Utils.getWeeklyExpiryDayDate()
        todayDate = Utils.getTimeOfToDay(0, 0, 0)
        if expiryDate - timedelta(days=1) == todayDate:
            return True
        return False

    @staticmethod
    def getNearestStrikePrice(price, index):
        nearestMultiple = Utils.get_nearest_multiple(index)
        inputPrice = int(price)
        remainder = int(inputPrice % nearestMultiple)
        if remainder < int(nearestMultiple / 2):
            return inputPrice - remainder
        else:
            return inputPrice + (nearestMultiple - remainder)

    @staticmethod
    def round_time(dt, rnd):
        crt = dt.replace(second=0, microsecond=0)
        min = crt.minute % rnd
        dt = crt - timedelta(minutes=min)
        return dt

    # TODO: Write these methods to return the lot_size and nearest_multiple for a particular index.

    @staticmethod
    def get_nearest_multiple(index):
        index_mapping = {
            INDICES.NIFTY50: 50,
            INDICES.NIFTYBANK: 100,
            INDICES.NIFTYFIN: 50
        }
        return index_mapping.get(index, None)

    @staticmethod
    def get_lot_size(index):
        index_mapping = {
            INDICES.NIFTY50: 75,
            INDICES.NIFTYBANK: 35,
            INDICES.NIFTYFIN: 65
        }
        return index_mapping.get(index, None)

    
    @staticmethod
    def get_index_symbol(index):
        index_mapping = {
            INDICES.NIFTY50: 'NIFTY',
            INDICES.NIFTYBANK: 'BANKNIFTY',
            INDICES.NIFTYFIN: 'FINNIFTY'
        }
        for key, value in index_mapping.items():
            if value == index:
                return key
        return None
    
    @staticmethod
    def get_rounddown_value_of_tick(price):
        if price <= 15000:
            tick_size = 0.05
        elif price <= 30000:
            tick_size = 0.10
        else:
            tick_size = 0.20

        if price % tick_size == 0:
            return price
        else:
            return (price // tick_size) * tick_size
        
    @staticmethod
    def isToday(ts):
        return datetime.fromtimestamp(ts).date() == datetime.today().date()

    
    
    

