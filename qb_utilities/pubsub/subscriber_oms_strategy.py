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


class Subscriber:
    consumer = None
    listeners = []
    running = False
    topics = {'SAMPLE-TSS'}
    task = None

    def init():
        BOOTSTRAP_SERVERS = [KafkaConfig.URL]
        Subscriber.consumer = KafkaConsumer(bootstrap_servers=BOOTSTRAP_SERVERS,
                                            value_deserializer=lambda x: x.decode('utf-8'))
        Subscriber.task = threading.Thread(name="kafka-strategy-subscriber", target=Subscriber.run, daemon=True)
        

    def register_listener(listener):
        Subscriber.listeners.append(listener)

    def unregister_listener(listener):
        if len(Subscriber.listeners) == 0:
            Subscriber.running = False
        else:
            Subscriber.listeners.remove(listener)

    def subscribe(topics):
        if Subscriber.consumer == None:
            Subscriber.init()

        for topic in topics:
            Subscriber.topics.add(topic)

        Subscriber.consumer.subscribe(topics=list(Subscriber.topics))

        if not Subscriber.running:
            Subscriber.start()

    def unsubscribe(topics):
        for topic in topics:
            Subscriber.topics.remove(topic)

        Subscriber.consumer.subscribe(topics=list(Subscriber.topics))

    def run():
        logging.info(f'Task : {Subscriber.task.name} started!')
        while Subscriber.running:
            try:
                Subscriber.consumer.poll(timeout_ms=10)

                for data in Subscriber.consumer:
                    msg = Message(json.loads(data.value))
                    for listener in Subscriber.listeners:
                        listener(msg)

                # time.sleep(POLL_INTERVAL)
            except Exception as e:
                logging.debug(f'Subscriber loop exception.')
                print(str(e))
                continue

        Subscriber.consumer.close()
        logging.info(f'Task : {Subscriber.task.name} exited!')

    def start():
        Subscriber.running = True
        Subscriber.task.start()

    def stop():
        Subscriber.running = False
        # Exit thread by publishing dummy message in Kafka
