import time
from kafka import KafkaConsumer
import json
from qb_utilities.logger.logger import logging
import threading
from qb_utilities.config.config import KafkaConfig

POLL_INTERVAL = 0.5  # secs


class NullDecoder(json.JSONDecoder):
    def __init__(self, *args, **kwargs):
        super().__init__(object_hook=self.object_hook, *args, **kwargs)

    def object_hook(self, obj):
        for key, value in obj.items():
            if value == 'null':
                obj[key] = None
        return obj


class Message(object):
    def __init__(self, data):
        self.__dict__ = json.loads(data, cls=NullDecoder)


class Ticker:
    consumer = None
    listeners = []
    running = False
    topics = {'ticks_nifty_optionChain_Socket', 'ticks_index_spot_future_Socket'}
    task = None
    # topic = f'tick_nifty_optionChain'
    # topic = f'tick_bankNifty_optionChain'


    def init():
        BOOTSTRAP_SERVERS = [KafkaConfig.URL]
        Ticker.consumer = KafkaConsumer(bootstrap_servers=BOOTSTRAP_SERVERS,
                                            value_deserializer=lambda x: x.decode('utf-8'))
        Ticker.task = threading.Thread(name="kafka-ticker-subscriber", target=Ticker.run, daemon=True)
        

    def register_listener(listener):
        Ticker.listeners.append(listener)

    def unregister_listener(listener):
        if len(Ticker.listeners) == 0:
            Ticker.running = False
        else:
            Ticker.listeners.remove(listener)

    def subscribe(topics):
        if Ticker.consumer == None:
            Ticker.init()

        for topic in topics:
            Ticker.topics.add(topic)

        Ticker.consumer.subscribe(topics=Ticker.topics)

        if not Ticker.running:
            Ticker.start()

    def unsubscribe(topics):
        for topic in topics:
            Ticker.topics.remove(topic)

        Ticker.consumer.subscribe(topics=Ticker.topics)

    def run():
        logging.info(f'Task : {Ticker.task.name} started!')
        while Ticker.running:
            try:
                Ticker.consumer.poll(timeout_ms=10)

                for data in Ticker.consumer:
                    msg = Message(json.loads(data.value))
                    for listener in Ticker.listeners:
                        listener(msg)

                # time.sleep(POLL_INTERVAL)
            except Exception as e:
                logging.debug(f'Ticker loop exception.')
                print(str(e))
                continue

        Ticker.consumer.close()
        logging.info(f'Task : {Ticker.task.name} exited!')

    def start():
        Ticker.running = True
        Ticker.task.start()

    def stop():
        Ticker.running = False
        # Exit thread by publishing dummy message in Kafka