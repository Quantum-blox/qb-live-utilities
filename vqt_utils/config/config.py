import os
from os.path import join, dirname, exists
from dotenv import load_dotenv

if(exists('.env')):
    dotenv_path = join('.env')
    load_dotenv(dotenv_path)

class DatabaseConfig:
    USER = os.environ.get("DATABASE_USERNAME")
    PASSWORD = os.environ.get("DATABASE_PASSWORD")
    DB_NAME = os.environ.get("DATABASE_NAME")
    HOST = os.environ.get("DATABASE_HOST")
    PORT = os.environ.get("DATABASE_PORT")

class KafkaConfig:
    URL = os.environ.get("KAFKA_URL")

class TelegramConfig:
    API_TOKEN = os.environ.get("TELEGRAM_API_TOKEN")
    VQT_ADMIN_ID = os.environ.get("TELEGRAM_VQT_ADMIN_ID")