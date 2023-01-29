from kafka import KafkaConsumer  
import json
import logging
import threading

BOOTSTRAP_SERVERS = ['localhost:9092']

def subscribe(topic, listener):
    # Poll kafka
    logging.debug(f'topic : {topic}')
    def poll():
        # Initialize consumer Instance
        consumer = KafkaConsumer(topic, bootstrap_servers=BOOTSTRAP_SERVERS)
        consumer.poll(timeout_ms=10)
        
        for msg in consumer:
            data = json.loads(msg.value.decode('utf8').replace("'", '"'))
            listener(data, topic, msg)
    
    t1 = threading.Thread(name= "kafka-topic-" + topic, target=poll)
    t1.start()
