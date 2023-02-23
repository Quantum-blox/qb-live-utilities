import requests

class Telegram:

    TOKEN = '6031388028:AAHODRI56jEV6IrJUxY0BEYvARGKB62UXkM'
    GROUP_CHAT_ID = '-804016432'
    CHAT_ID = '1274378394'
   
    @staticmethod
    def send_message(message):
        url = f"https://api.telegram.org/bot{Telegram.TOKEN}/sendMessage?chat_id={Telegram.GROUP_CHAT_ID}&text={message}"
        requests.get(url)
        