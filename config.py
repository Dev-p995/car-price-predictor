import os
import logging

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# File Paths
MODEL_PATH = os.path.join(BASE_DIR, "LinearRegressionmodel.pkl")
CSV_PATH = os.path.join(BASE_DIR, "Cleaned_Car_data.csv")
DB_PATH = os.path.join(BASE_DIR, "marketplace.db")

# Application Settings
DEBUG = True
PORT = 5001
HOST = "0.0.0.0"

# Database Configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "car_marketplace")

# Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)

def get_logger(name):
    return logging.getLogger(name)
