import os 

from dotenv import load_dotenv

load_dotenv()

TEST_FILE_PATH = os.environ.get("TEST_FILE_PATH")

# Anomaly detection metrics 
LARGE_TRANSACTION_THRESHOLD = 1000
WEEKEND_TRANSACTION_THRESHOLD = 1000
SMALL_TRANSACTION_THRESHOLD = 50
FREQUENT_TRANSACTION_COUNT = 10
VELOCITY_TIME_WINDOW_MINUTES = 60
VULNERABLE_ROUND_NUMBER_THRESHOLD = 1000

# CSV result output directory
OUTPUT_DIR = os.environ.get("OUTPUT_DIR") or "data/output/"


LOG_FILE = "logs/financial_processor.log"