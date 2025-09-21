import redis
import os
import logging
from dotenv import load_dotenv

load_dotenv()

class RedisStream:
    def __init__(self):
        self.redis_client = redis.Redis(
            host=os.getenv("REDIS_HOST"),
            port=int(os.getenv("REDIS_PORT")),
            decode_responses=True,
        )

        self.STREAM_NAME = os.getenv("REDIS_STREAM")
        self.LOG_STREAM = os.getenv("REDIS_LOG_STREAM")


    def redis_xadd(self,order):
        order_dict = {
                    k: str(v) if v is not None else ""
                    for k, v in order.__dict__.items()
                }
        print(f"Order {order.order_id} data to be saved: {order_dict}")
        self.redis_client.xadd(self.STREAM_NAME, order_dict)

    def redis_logs_xadd(self, log_data):
        self.redis_client.xadd(self.LOG_STREAM, log_data)