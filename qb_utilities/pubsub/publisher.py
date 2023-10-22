from json import dumps  
from kafka import KafkaProducer  
from qb_utilities.config.config import KafkaConfig

class Publisher:

    @staticmethod
    def get_producer():
        print("config['url'] : ",KafkaConfig.URL)
        producer = KafkaProducer(  
            bootstrap_servers = [KafkaConfig.URL],  
            value_serializer = lambda x:dumps(x, default=str).encode('utf-8')  
        )
        return producer