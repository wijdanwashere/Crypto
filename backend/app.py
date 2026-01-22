import threading
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from utils import clean_and_analyse
from config import Config
from database import connect_db_with_retry, connect_postgres
from kafka_producer import run_producer
from kafka_consumer import create_consumer, insert_into_postgres

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f'postgresql://{Config.POSTGRES_USER}:{Config.POSTGRES_PASSWORD}@{Config.POSTGRES_HOST}:{Config.POSTGRES_PORT}/{Config.POSTGRES_DB}'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class CryptoData(db.Model):
    __tablename__ = 'crypto_data'
    id = db.Column(db.Integer, primary_key=True)
    api_source = db.Column(db.String(50))  
    crypto_id = db.Column(db.String(100))  
    name = db.Column(db.String(50))
    symbol = db.Column(db.String(10), index=True)
    price = db.Column(db.Float(10))
    market_cap = db.Column(db.String(20))
    timestamp = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    ema = db.Column(db.Float(10))
    rsi = db.Column(db.Float(10))
    bollinger_upper = db.Column(db.Float(10))
    bollinger_lower = db.Column(db.Float(10))
    roc = db.Column(db.Float(10))

def run_consumer():
    """Consumer thread that reads from Kafka and inserts into PostgreSQL."""
    connection =  connect_postgres()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crypto_data (
            id SERIAL PRIMARY KEY,
            api_source VARCHAR(50),
            crypto_id VARCHAR(100),
            name VARCHAR(50),
            symbol VARCHAR(10),
            price VARCHAR(20),
            market_cap VARCHAR(20),
            timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            ema FLOAT,
            rsi FLOAT,
            bollinger_upper FLOAT,
            bollinger_lower FLOAT,
            roc FLOAT
        )
    """)
    connection.commit()
    consumer = create_consumer()

    try:
        print("Consumer started and listening for messages...")
        for message in consumer:
            crypto_data = message.value
            print(f"Processing message from Kafka...")
            with app.app_context():
                previous_crypto = get_crypto_data(days=14)
                previous_crypto = previous_crypto.json if previous_crypto else {}
            clean_crypto_data = clean_and_analyse(crypto_data, previous_crypto)
            insert_into_postgres(clean_crypto_data, connection, cursor)

    except Exception as e:
        print(f"Error in consumer: {e}")
    finally:
        cursor.close()
        connection.close()
        print("Consumer database connection closed.")

@app.route('/crypto', methods=['GET'])
def get_crypto_data(days=0):
    data = CryptoData.query.order_by(CryptoData.timestamp.desc()).limit(days).all()

    return jsonify([{
        "id": item.id,
        "api_source": item.api_source,
        "crypto_id": item.crypto_id,
        "name": item.name,
        "symbol": item.symbol,
        "price": item.price,
        "market_cap": item.market_cap,
        "timestamp": item.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        "ema": item.ema,
        "rsi": item.rsi,
        "bollinger_upper": item.bollinger_upper,
        "bollinger_lower": item.bollinger_lower,
        "roc": item.roc
    } for item in data])

@app.route('/crypto', methods=['POST'])
def add_crypto_data():
    data = request.get_json()
    new_entry = CryptoData(
        api_source=data.get('api_source', ''),
        crypto_id=data.get('crypto_id', ''),
        name=data.get('name', ''),
        symbol=data.get('symbol', ''),
        price=data.get('price', ''),
        market_cap=data.get('market_cap', ''),
        ema=data.get('ema', ''),
        rsi=data.get('rsi', ''),
        bollinger_upper=data.get('bollinger_upper', ''),
        bollinger_lower=data.get('bollinger_lower', ''),
        roc=data.get('roc', '')
    )
    try:
        db.session.add(new_entry)
        db.session.commit()
        return jsonify({"message": "Data added successfully"}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Error adding data: {e}")
        return jsonify({"message": "Failed to add data"}), 500


if __name__ == '__main__':
    try:
        Config.validate()
    except ValueError as e:
        print(f"Erreur de configuration : {e}")
        exit(1)
    connect_db_with_retry(db,app)

    # Démarrer les threads du producteur et du consommateur
    producer_thread = threading.Thread(target=run_producer)
    consumer_thread = threading.Thread(target=run_consumer)

    producer_thread.start()
    consumer_thread.start()

    # Lancer l'application Flask
    app.run(host='0.0.0.0', port=5001)
