from kafka import KafkaConsumer  
import json
from logger.logger import logging
import threading
from config.config import KafkaConfig

def subscribe(topic, listener):
    # Poll kafka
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
