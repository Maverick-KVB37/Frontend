import os
from dotenv import load_dotenv
from pymongo import MongoClient
import logging

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/clinical_db")
db_name = "clinical_db"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # Test connection
    client.admin.command('ping')
    logger.info(f"[MongoDB] Connected successfully to {MONGO_URI}")
    
    db = client[db_name]
except Exception as e:
    logger.error(f"[MongoDB] Connection failed: {e}")
    db = None # Application will need to handle this
