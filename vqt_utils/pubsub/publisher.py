from json import dumps  
from kafka import KafkaProducer  

class Publisher:

    @staticmethod
    def get_producer():
        producer = KafkaProducer(  
            bootstrap_servers = ['localhost:9092'],  
            value_serializer = lambda x:dumps(x, default=str).encode('utf-8')  
        )
        return producer