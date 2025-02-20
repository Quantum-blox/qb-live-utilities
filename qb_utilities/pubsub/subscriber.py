from kafka import KafkaConsumer
import json
from qb_utilities.logger.logger import logging
import threading
from qb_utilities.config.config import KafkaConfig

def subscribe(topic, listener):
    # Poll kafka
    print("subscribe called !!!")

    logging.info("subscribe called !!!")
    logging.info(f'topic : {topic}')

    logging.debug(f'topic : {topic}')
    def poll():
        BOOTSTRAP_SERVERS = [KafkaConfig.URL]
        # Initialize consumer Instance
        consumer = KafkaConsumer(topic, bootstrap_servers=BOOTSTRAP_SERVERS)
        consumer.poll(timeout_ms=10)
        
        for msg in consumer:
            data = json.loads(msg.value.decode('utf8').replace("'", '"'))
            listener(topic, data)
    
    t1 = threading.Thread(name= "kafka-topic-" + topic, target=poll)
    t1.start()

