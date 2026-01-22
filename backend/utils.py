''' This file contains utility functions that are used in the backend. '''
import pandas as pd

def clean_and_analyse(crypto_data, previous_crypto):
    ''' This function cleans and analyses the data. '''
    # Clean the data
    clean_crypto_data = clean(crypto_data)

    # Add the data
    previous_crypto.append(clean_crypto_data)

    # Analyse the data
    clean_crypto_data_analyse = analyse_data(clean_crypto_data)

    return clean_crypto_data_analyse
 
def clean(data):
    ''' This function cleans the data. '''
    try:
        required_keys = ['api_source', 'crypto_id', 'name', 'symbol', 'price', 'market_cap']
        for key in required_keys:
            if key not in data or not data[key]:
                raise ValueError(f"Missing required key: {key}")

        data['price'] = float(data['price']) if data.get('price') else 0.0
        data['market_cap'] = str(data.get('market_cap', '0')).replace(',', '')
        data['symbol'] = data['symbol'].strip().upper()

        print("Data cleaned successfully.")
        return data

    except Exception as e:
        print(f"Error cleaning data: {e}")
        return None

def analyse_data(clean_crypto_data):
    ''' This function analyses the data. '''
    # Transform the data into a DataFrame
    if not isinstance(clean_crypto_data, pd.DataFrame):
        if isinstance(clean_crypto_data, dict):
            clean_crypto_data = pd.DataFrame([clean_crypto_data])
        else:
            clean_crypto_data = pd.DataFrame([clean_crypto_data], columns=["value"])

    clean_crypto_data['price'] = pd.to_numeric(clean_crypto_data['price'], errors='coerce')

    # Moyenne mobile exponentielle (ema)
    copy = clean_crypto_data.copy()
    clean_crypto_data['ema'] = clean_crypto_data.groupby('symbol')['price'].transform(lambda x: x.ewm(span=14, adjust=False).mean())


    # Relative Strength Index (RSI)
    copy = clean_crypto_data.copy()
    copy['price_diff'] = copy['price'].diff()
    copy['gain'] = copy['price_diff'].apply(lambda x: x if x > 0 else 0)
    copy['loss'] = copy['price_diff'].apply(lambda x: -x if x < 0 else 0)
    copy['avg_gain'] = copy['gain'].ewm(span=14, adjust=False).mean()
    copy['avg_loss'] = copy['loss'].ewm(span=14, adjust=False).mean()
    clean_crypto_data['rsi'] = 100 - (100 / (1 + (copy['avg_gain'] / copy['avg_loss'])))

    # Bollinger Bands
    copy = clean_crypto_data.copy()
    bollinger_window = 14 # Période pour la moyenne mobile
    std_multiplier = 2     # Multiplicateur de l'écart-type

    copy['sma'] = copy['price'].rolling(window=bollinger_window).mean()
    copy['std'] = copy['price'].rolling(window=bollinger_window).std()

    clean_crypto_data['bollinger_upper'] = copy['sma'] + (std_multiplier * copy['std'])
    clean_crypto_data['bollinger_lower'] = copy['sma'] - (std_multiplier * copy['std'])

    # Rate of Change, ROC
    copy = clean_crypto_data.copy()
    clean_crypto_data['roc'] = ((copy['price'] - copy['price'].shift(12)) / copy['price'].shift(12)) * 100

    # Transform the DataFrame back to a dictionary
    clean_crypto_data = clean_crypto_data.iloc[-1].to_dict()
    return clean_crypto_data

