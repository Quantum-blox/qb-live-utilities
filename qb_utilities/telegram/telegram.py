from qb_utilities.config.config import TelegramConfig
import requests

class Telegram:
    
    @staticmethod
    def send_message(message):
        url = f"https://api.telegram.org/bot{TelegramConfig.API_TOKEN}/sendMessage"
        queries = f"chat_id={TelegramConfig.QB_ADMIN_ID}&text={message}"
        requests.get(f"{url}?{queries}")
    