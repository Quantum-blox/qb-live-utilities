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
    
class VisenDatabaseConfig:
    USER = os.environ.get("VISEN_DATABASE_USERNAME")
    PASSWORD = os.environ.get("VISEN_DATABASE_PASSWORD")
    DB_NAME = os.environ.get("VISEN_DATABASE_NAME")
    HOST = os.environ.get("VISEN_DATABASE_HOST")
    PORT = os.environ.get("VISEN_DATABASE_PORT")

class TickDatabaseConfig:
    USER = os.environ.get("TICK_DATABASE_USERNAME")
    PASSWORD = os.environ.get("TICK_DATABASE_PASSWORD")
    DB_NAME = os.environ.get("TICK_DATABASE_NAME")
    HOST = os.environ.get("TICK_DATABASE_HOST")
    PORT = os.environ.get("TICK_DATABASE_PORT")
    
class TSDBConfig:
    USER = os.environ.get("TSDB_USERNAME")
    PASSWORD = os.environ.get("TSDB_PASSWORD")
    DB_NAME = os.environ.get("TSDB_NAME")
    HOST = os.environ.get("TSDB_HOST")
    PORT = os.environ.get("TSDB_PORT")

class KafkaConfig:
    URL = os.environ.get("KAFKA_URL")

class TelegramConfig:
    API_TOKEN = os.environ.get("TELEGRAM_API_TOKEN")
    QB_ADMIN_ID = os.environ.get("TELEGRAM_QB_ADMIN_ID")