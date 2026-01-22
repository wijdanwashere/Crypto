
# Projet Kafka & PostgreSQL : 
# Producteur, Consommateur et Nettoyage de Données

Ce projet implémente un système basé sur Kafka pour produire et consommer des données.   
Les données consommées sont insérées dans une table PostgreSQL (`crypto`) avant elles sont nettoyées …

## Fonctionnalités principales

- **Kafka Producteur & Consommateur** :
  - Le producteur Kafka génère des messages.
  - Le consommateur Kafka insère les messages dans la table PostgreSQL `crypto`.

- **Nettoyage de données** :
  - Les données brutes sont nettoyées : 
      - uniformalisation 
      - symbole en index (+ rapide pour les requetes)
  puis insérées dans `crypto` sont récupérées,   

- **PostgreSQL** :
  - Gestion de une tables :
    - `crypto` : Contient les données brutes.

## Prérequis

- **Environnement Python** :
  - Python 3.9 ou version ultérieure.
  - Bibliothèques nécessaires :
    ```pip install -r requirements.txt```


- **PostgreSQL** :
  - Une base de données PostgreSQL configurée.
  - Informations de connexion nécessaires pour online :
    - `dbname` : Nom de la base de données.
    - `user` : Nom d'utilisateur PostgreSQL.
    - `password` : Mot de passe de l'utilisateur.
    - `host` : Adresse du serveur PostgreSQL.
    - `port` : Port PostgreSQL (par défaut : `5432`).
- Information pour le .env :
````
# Environment Variables Local Development
POSTGRES_USER=admin
POSTGRES_PASSWORD=password
POSTGRES_DB=defaultdb
POSTGRES_HOST=db
POSTGRES_PORT=5432


# Environment Variables for Production
# POSTGRES_USER=postgres
# POSTGRES_PASSWORD=T-DAT-901
# POSTGRES_DB=postgres
# POSTGRES_HOST=51.210.103.116
# POSTGRES_PORT=5432

#PGadmin Configuration
PGADMIN_DEFAULT_EMAIL=admin@example.com
PGADMIN_DEFAULT_PASSWORD=root
 
# Kafka Configuration
KAFKA_BROKER_URL=kafka:9092
KAFKA_BROKER_ID=1
KAFKA_ZOOKEEPER_CONNECT=zookeeper:2181
KAFKA_LISTENERS=PLAINTEXT://0.0.0.0:9092
KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://kafka:9092
KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=PLAINTEXT:PLAINTEXT
KAFKA_INTER_BROKER_LISTENER_NAME=PLAINTEXT
KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1
KAFKA_TOPIC=crypto_data
 
# Fetch Interval
# 1 minute : 60
# 10 minutes : 600
# 30 minutes : 1800
# 1 hour : 3600
FETCH_INTERVAL_SECONDS=600
````

- **Kafka** :
  - Un cluster Kafka fonctionnel pour gérer les topics de producteur et de consommateur.
  À installer.  


### Docker 

Premiere fois : ```docker compose up --build```  
Delete : ```docker compose down```  
Lancé : ```docker compose up```  

### Markdown in PDF 

```pandoc -o rapport.pdf README.md --pdf-engine=weasyprint --metadata title="T-DAT-901-PAR_22"```