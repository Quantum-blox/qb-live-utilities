
class Msg:
    UPDATE_STOPLOSS = 'update_stoploss'
    UPDATE_ENTRY = 'update_entry'
    NEW_TRADE = 'new_trade'
    CANCEL_TRADE = 'cancel_trade'      

    BROKER_ORDER_UPDATE = "broker_order_update" # Received from BROKER    
    CANCEL_ORDER = 'cancel_order' # Received from UI & BROKER
    