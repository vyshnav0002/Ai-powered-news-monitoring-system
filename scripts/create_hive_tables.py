# scripts/create_hive_table.py

import subprocess
import os
import sys

# ✅ Add root to path so "utils" can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.logger import get_logger

logger = get_logger(__name__)

hive_create_sql = """
CREATE EXTERNAL TABLE IF NOT EXISTS misinformation_data (
  id STRING,
  text_clean STRING,
  sentiment_score FLOAT,
  misinformation_label INT,
  topic_0 FLOAT,
  topic_1 FLOAT,
  topic_2 FLOAT,
  topic_3 FLOAT,
  topic_4 FLOAT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/hive/warehouse/misinformation_data';
"""

def create_table():
    try:
        logger.info("📊 Creating Hive table...")
        command = f"""docker exec -i hive-server bash -c "beeline -u jdbc:hive2://localhost:10000 -e \\"{hive_create_sql}\\"" """
        subprocess.run(command, shell=True, check=True)
        logger.info("✅ Hive table created successfully.")
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Hive table creation failed: {e}")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    create_table()
