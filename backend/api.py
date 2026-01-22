'''Logic to fetch data from APIs'''

import os
import time
import requests
from jsonpath_ng import parse
import yaml


def load_api_configs(config_file='apis.yaml'):
    """Load API configurations from a YAML file."""
    config_file_path = os.path.join(os.path.dirname(__file__), config_file)
    with open(config_file_path, 'r') as f:
        config = yaml.safe_load(f)
    return config['apis']

def fetch_api_data(api_config):
    """Fetch data from a single API based on its configuration."""
    data_collected = []
    base_url = api_config['base_url']
    endpoint = api_config['endpoint']
    params = api_config.get('params', {}).copy()
    headers = api_config.get('headers', {})
    api_key = api_config.get('api_key')

    if api_key:
        headers['Authorization'] = f"Bearer {api_key}"

    pagination = api_config.get('pagination', {})
    param_name = pagination.get('param_name')
    max_pages = pagination.get('max_pages', 1)

    data_path = api_config.get('data_path', '$') 

    for page in range(1, max_pages + 1):
        if param_name:
            params[param_name] = page
        try:
            response = requests.get(f"{base_url}{endpoint}", params=params, headers=headers, timeout=10)
            if response.status_code == 200:
                json_data = response.json()
                jsonpath_expr = parse(data_path)
                matches = [match.value for match in jsonpath_expr.find(json_data)]
                data_collected.extend(matches)
                print(f"Fetched {len(matches)} items from {api_config['name']} page {page}")
                print(f"Fetched page {page} from {api_config['name']}")
            elif response.status_code == 429:
                print(f"Rate limit exceeded for {api_config['name']}. Waiting for 60 seconds...")
                time.sleep(60)  
                continue  
            else:
                print(f"Failed to fetch data from {api_config['name']} page {page}: {response.status_code}")
                break
        except requests.RequestException as e:
            print(f"Error fetching data from {api_config['name']} page {page}: {e}")
            break
        time.sleep(1)

    return data_collected