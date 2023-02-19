import json
import os
import logging

def get_config():
    with open('./config/config.json', 'r') as server:
        return json.load(server)
        
def get_server_config():
    config = get_config()
    return config['server']

def get_system_config():
    config = get_config()
    return config['system']

def get_broker_app_config():
    config = get_config()
    return config['broker_app']

def get_database_config():
    config = get_config()
    return config['database']

def get_kafka():
    config = get_config()
    return config['kafka']

def get_timestamps_data():
    server_config = get_server_config()
    timestamps_filepath = os.path.join(
        server_config['deployDir'], 'timestamps.json')
    if os.path.exists(timestamps_filepath) == False:
        return {}
    timestamps_file = open(timestamps_filepath, 'r')
    timestamps = json.loads(timestamps_file.read())
    return timestamps


def save_timestamps_data(timestamps={}):
    server_config = get_server_config()
    timestamps_filepath = os.path.join(
        server_config['deployDir'], 'timestamps.json')
    with open(timestamps_filepath, 'w') as timestampsFile:
        json.dump(timestamps, timestampsFile, indent=2)
    logging.debug("saved timestamps data to file " + timestamps_filepath)
