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
