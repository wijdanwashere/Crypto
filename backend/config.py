''' Read environment variables from .env file and store them in Config class '''

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    POSTGRES_USER = os.getenv('POSTGRES_USER')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')
    POSTGRES_HOST = os.getenv('POSTGRES_HOST')  
    POSTGRES_PORT = os.getenv('POSTGRES_PORT')
    POSTGRES_DB = os.getenv('POSTGRES_DB')

    KAFKA_BROKER_URL = os.getenv('KAFKA_BROKER_URL')
    KAFKA_TOPIC = os.getenv('KAFKA_TOPIC')

    FETCH_INTERVAL_SECONDS = int(os.getenv('FETCH_INTERVAL_SECONDS'))

    @classmethod
    def validate(cls):
        missing_vars = [
            var_name for var_name, value in cls.__dict__.items()
            if not var_name.startswith('__') and not callable(value) and (value is None or value == '')
        ]
        if missing_vars:
            raise ValueError(f"The following variables are missing or null: {', '.join(missing_vars)}")

        try:
            cls.FETCH_INTERVAL_SECONDS = int(cls.FETCH_INTERVAL_SECONDS)
        except (ValueError, TypeError):
            raise ValueError("FETCH_INTERVAL_SECONDS doit être un entier valide.")