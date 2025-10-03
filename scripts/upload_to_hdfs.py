import subprocess
import os
import sys

# Add root for utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.logger import get_logger

logger = get_logger(__name__)

def run_cmd(command: list, description: str):
    logger.info(f"▶️ {description}: {' '.join(command)}")
    try:
        subprocess.run(command, check=True)
        logger.info("✅ Success")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Command failed: {e}")
        return False

def is_namenode_running():
    try:
        output = subprocess.check_output(
            ["docker", "inspect", "-f", "{{.State.Running}}", "namenode"]
        ).decode().strip()
        return output == "true"
    except subprocess.CalledProcessError:
        return False

def upload_to_hdfs():
    local_csv = "data/combined_data.csv"
    hdfs_path = "/user/hive/warehouse/misinformation_data/combined_data.csv"
    part_file_path = "/user/hive/warehouse/misinformation_data/part-00000"
    container_tmp = "/tmp/combined_data.csv"

    if not os.path.exists(local_csv):
        logger.error("❌ CSV file not found. Run export_to_hive.py first.")
        return

    if not is_namenode_running():
        logger.error("❌ Namenode container is not running. Please start it first with: docker start namenode")
        return

    logger.info("📤 Uploading CSV to HDFS...")

    if not run_cmd(["docker", "cp", local_csv, f"namenode:{container_tmp}"],
                   "Copy CSV to namenode container"):
        return

    if not run_cmd(["docker", "exec", "namenode", "hdfs", "dfs", "-mkdir", "-p",
                    "/user/hive/warehouse/misinformation_data"],
                   "Create target HDFS directory"):
        return

    if not run_cmd(["docker", "exec", "namenode", "hdfs", "dfs", "-put", "-f",
                    container_tmp, hdfs_path],
                   "Upload CSV to HDFS"):
        return

    # ✅ Rename combined_data.csv to part-00000 so Hive recognizes it
    if not run_cmd(["docker", "exec", "namenode", "hdfs", "dfs", "-mv",
                    hdfs_path, part_file_path],
                   "Rename file for Hive compatibility"):
        return

    logger.info(f"✅ File successfully renamed to: {part_file_path}")

if __name__ == "__main__":
    upload_to_hdfs()
