#!/usr/bin/env python3
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

api_key = os.getenv("GEMINI_API_KEY", "").strip()
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

response = requests.get(url)
if response.status_code == 200:
    models = response.json().get('models', [])
    print(f"Available models ({len(models)}):")
    for model in models:
        name = model.get('name', 'Unknown')
        methods = model.get('supportedGenerationMethods', [])
        print(f"  {name} - Methods: {methods}")
else:
    print(f"Error: {response.status_code}")
    print(response.text)