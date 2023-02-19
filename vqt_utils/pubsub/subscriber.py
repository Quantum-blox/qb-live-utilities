from kafka import KafkaConsumer  
import json
import logging
import threading
from vqt_utils.config.config import get_kafka

def subscribe(topic, listener):
    # Poll kafka
    logging.debug(f'topic : {topic}')
    def poll():
        config = get_kafka()
        BOOTSTRAP_SERVERS = [config['url']]
        # Initialize consumer Instance
        consumer = KafkaConsumer(topic, bootstrap_servers=BOOTSTRAP_SERVERS)
        consumer.poll(timeout_ms=10)
        
        for msg in consumer:
            data = json.loads(msg.value.decode('utf8').replace("'", '"'))
            listener(data, topic, msg)
    
    t1 = threading.Thread(name= "kafka-topic-" + topic, target=poll)
    t1.start()
