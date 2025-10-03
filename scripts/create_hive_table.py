import subprocess

print("📦 Creating Hive table...")

hql = """
DROP TABLE IF EXISTS misinformation_data;

CREATE EXTERNAL TABLE misinformation_data (
    id STRING,
    text_clean STRING,
    sentiment_score DOUBLE,
    misinformation_label INT,
    topic_0 DOUBLE,
    topic_1 DOUBLE,
    topic_2 DOUBLE,
    topic_3 DOUBLE,
    topic_4 DOUBLE
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES (
    "separatorChar" = ",",
    "quoteChar" = "\\\"",
    "escapeChar" = "\\\\"
)
STORED AS TEXTFILE
LOCATION '/user/hive/warehouse/misinformation_data'
TBLPROPERTIES ("skip.header.line.count"="1");
"""

def run_beeline_cmd(hql: str):
    cmd = [
        "docker", "exec", "-i", "docker-hive-hive-server-1",  # adjust container name if needed
        "beeline", "-u", "jdbc:hive2://localhost:10000", "-e", hql
    ]
    subprocess.run(cmd, check=True)

run_beeline_cmd(hql)
print("✅ Hive table recreated successfully.")
