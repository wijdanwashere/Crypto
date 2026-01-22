'''DB connection'''

import time
import sys
import psycopg2
from config import Config

def connect_db_with_retry(db,app, max_retries=5, delay=2):
    """Establish a connection to the database with retries."""
    for _ in range(max_retries):
        try:
            with app.app_context():
                db.create_all()
            print("Database connected and tables created")
            return
        except Exception as e:
            print(f"Database connection failed: {e}. Retrying in {delay} seconds...")
            time.sleep(delay)
    print("Failed to connect to database after several retries")
    sys.exit(1)

def connect_postgres(max_retries=5, delay=2):
    """Establish a connection to PostgreSQL with retries."""
    for _ in range(max_retries):
        try:
            connection = psycopg2.connect(
                host=Config.POSTGRES_HOST,
                port=Config.POSTGRES_PORT,
                database=Config.POSTGRES_DB,
                user=Config.POSTGRES_USER,
                password=Config.POSTGRES_PASSWORD
            )
            print("Consumer connected to PostgreSQL")
            return connection
        except psycopg2.OperationalError as e:
            print(f"Postgres connection error: {e}. Retrying in {delay} seconds...")
            time.sleep(delay)
    print("Failed to connect to PostgreSQL after several retries")
    sys.exit(1)
