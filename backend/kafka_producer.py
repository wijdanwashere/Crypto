'''Initialize Kafka Producer globally'''
import time
import json
import sys
from kafka import KafkaProducer
from kafka.errors import KafkaError
from api import fetch_api_data, load_api_configs
from config import Config

def create_producer(delay=2, max_retries=5):
    """Create a Kafka producer with retry logic in case of failure."""
    for _ in range(max_retries) :
        try:
            print(Config.KAFKA_BROKER_URL)
            producer = KafkaProducer(
                bootstrap_servers=[Config.KAFKA_BROKER_URL],
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            print("Producer connected to Kafka")
            return producer
        except KafkaError as e:
            print(f"Error connecting to Kafka producer: {e}. Retrying in {delay} seconds...")
            time.sleep(delay)
    print("Failed to connect to Kafka after several retries")
    sys.exit(1)


def run_producer():
    """Producer thread that fetches data from APIs and sends to Kafka."""
    api_configs = load_api_configs()
    producer = create_producer()

    while True:
        for api_config in api_configs:
            api_name = api_config['name']
            data = fetch_api_data(api_config)
            print(f"Total items fetched from {api_name}: {len(data)}")
            if data:
                for crypto in data:
                    try:
                        message = {
                            "api_source": api_name,
                            "crypto_id": crypto.get('id', ''),
                            "name": crypto.get('name', ''),
                            "symbol": crypto.get('symbol', ''),
                            "price": str(crypto.get('current_price', '')),
                            "market_cap": str(crypto.get('market_cap', ''))
                        }
                        producer.send(Config.KAFKA_TOPIC, value=message)
                        # print(f"Sent to Kafka: {message}")
                    except Exception as e:
                        print(f"Error preparing message for {api_name}: {e}")
                producer.flush() 
            else:
                print(f"No data fetched from {api_name}")
        time.sleep(Config.FETCH_INTERVAL_SECONDS) 
