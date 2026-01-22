""" This module contains the logic to consume messages from Kafka and insert them into PostgreSQL. """

import psycopg2
import json
import time
import sys
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from config import Config

def create_consumer(max_retries=5, delay=2):
    """Create a Kafka consumer with retry logic."""
    for _ in range(max_retries):
        try:
            consumer = KafkaConsumer(
                Config.KAFKA_TOPIC,
                bootstrap_servers=[Config.KAFKA_BROKER_URL],
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='crypto-group',
                value_deserializer=lambda x: json.loads(x.decode('utf-8'))
            )
            print("Consumer connected to Kafka")
            return consumer
        except KafkaError as e:
            print(f"Error connecting to Kafka consumer: {e}. Retrying in {delay} seconds...")
            time.sleep(delay)
    print("Failed to connect to Kafka after several retries")
    sys.exit(1)

def insert_into_postgres(data, connection, cursor):
    """Insert data into PostgreSQL, with error handling."""
    try:
        cursor.execute("""
            INSERT INTO crypto_data (
                api_source, crypto_id, name, symbol, price, market_cap, timestamp, ema, rsi, bollinger_upper, bollinger_lower, roc
            )
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), %s, %s, %s, %s, %s)
        """, (
            data.get('api_source'),
            data.get('crypto_id'),
            data.get('name'),
            data.get('symbol'),
            data.get('price'),
            data.get('market_cap'),
            data.get('ema'),
            data.get('rsi'),
            data.get('bollinger_upper'),
            data.get('bollinger_lower'),
            data.get('roc')
        ))
        connection.commit()
        print(f"Inserted into PostgreSQL...")

    except (Exception, psycopg2.DatabaseError) as e:
        print(f"Database insertion error: {e}")
        connection.rollback()

