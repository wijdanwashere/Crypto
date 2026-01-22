from backend.utils import clean

# Exemple de données à tester
test_data = {
    'api_source': 'CryptoAPI',
    'crypto_id': 'bitcoin',
    'name': 'Bitcoin',
    'symbol': ' BTC ',
    'price': '50000',
    'market_cap': '900,000,000,000'
}

# Appelle la fonction clean sur ces données
cleaned_data = clean(test_data)

# Affiche les résultats pour vérifier si le nettoyage fonctionne
if cleaned_data:
    print("Données nettoyées avec succès :")
    print(cleaned_data)
else:
    print("Erreur dans le nettoyage des données.")
