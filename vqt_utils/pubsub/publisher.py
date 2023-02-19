from json import dumps  
from kafka import KafkaProducer  
from vqt_utils.config.config import get_kafka

class Publisher:

    @staticmethod
    def get_producer():
        config = get_kafka()
        print("config['url'] : ",config['url'])
        producer = KafkaProducer(  
            bootstrap_servers = [config['url']],  
            value_serializer = lambda x:dumps(x, default=str).encode('utf-8')  
        )
        return producer