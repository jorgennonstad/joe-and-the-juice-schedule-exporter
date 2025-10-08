import os
from dotenv import load_dotenv

load_dotenv()

BEARER_TOKEN = os.getenv("BEARER_TOKEN")
API_URL = os.getenv("API_URL")
TIMELONN = float(os.getenv("TIMELONN", 205))  # fallback til 205 hvis ikke satt
