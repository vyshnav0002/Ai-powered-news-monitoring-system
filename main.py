import os
import sys
import argparse
from datetime import datetime
import subprocess

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.logger import get_logger

# 🔧 Argument parsing
parser = argparse.ArgumentParser(description="Run the full data processing pipeline or a specific step.")
parser.add_argument("--step", help="Run only a specific script (e.g., detect_misinformation.py)")
args = parser.parse_args()

# ✅ Setup logger with timestamped log file
log_file_path = f"logs/pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logger = get_logger(__name__, log_file=log_file_path)
logger.info("🚀 Starting the data processing pipeline...")

def run_script(script_path):
    logger.info(f"📜 Running: {script_path}")
    try:
        # Use venv Python
        venv_python = os.path.join(os.environ['VIRTUAL_ENV'], 'Scripts', 'python.exe')

        # ✅ Do not capture output to avoid UnicodeDecodeError on Windows
        subprocess.run([venv_python, script_path], check=True)

        logger.info(f"✅ Finished: {script_path}")
        return True

    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Script failed: {script_path}")
        return False

    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    scripts = [
        "scripts/collect_rss.py",
        #"scripts/collect_reddit.py",
        "scripts/summarize_articles.py",
        "scripts/analyze_sentiment.py",
        "scripts/extract_topics.py",
        "scripts/detect_misinformation.py",
        "scripts/export_to_hive.py",
        "scripts/upload_to_hdfs.py",
        #"scripts/create_hive_table.py",
        "scripts/visualize.py",
        #"scripts/upload_to_s3.py"
    ]

    for script in scripts:
        # ✅ If --step is passed, only run the matching script
        if args.step and not script.endswith(args.step):
            continue

        success = run_script(script)
        if not success:
            logger.error("⛔ Pipeline halted due to failure.")
            break

    logger.info("🏁 Data processing pipeline completed ✅")
