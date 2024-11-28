from json import dumps
from kafka import KafkaProducer
from qb_utilities.config.config import KafkaConfig


class Publisher:
    producer = None

    @staticmethod
    def get_producer():
        if Publisher.producer == None:
            Publisher.producer = KafkaProducer(
                bootstrap_servers=[KafkaConfig.URL],
                value_serializer=lambda x: dumps(
                    x, default=str).encode('utf-8')
            )
        return Publisher.producer
