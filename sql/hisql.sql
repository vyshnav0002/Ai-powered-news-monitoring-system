-- Use your database or create one
CREATE DATABASE IF NOT EXISTS news_project;
USE news_project;

-- Create external table for RSS articles
CREATE EXTERNAL TABLE IF NOT EXISTS rss_articles (
    source STRING,
    title STRING,
    link STRING,
    published STRING,
    summary STRING,
    sentiment STRING,
    sentiment_score FLOAT,
    topics ARRAY<STRING>,
    misinformation_label INT,
    misinformation_score FLOAT
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES (
    "ignore.malformed.json" = "true"
)
STORED AS TEXTFILE
LOCATION 's3://my-project-data-bucket-news-24052025/news-data/processed/rss/'
TBLPROPERTIES ("skip.header.line.count"="0");

-- Create external table for Reddit posts
CREATE EXTERNAL TABLE IF NOT EXISTS reddit_posts (
    source STRING,
    title STRING,
    link STRING,
    published STRING,
    summary STRING,
    sentiment STRING,
    sentiment_score FLOAT,
    topics ARRAY<STRING>,
    misinformation_label INT,
    misinformation_score FLOAT
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES (
    "ignore.malformed.json" = "true"
)
STORED AS TEXTFILE
LOCATION 's3://my-project-data-bucket-news-24052025/news-data/processed/reddit/'
TBLPROPERTIES ("skip.header.line.count"="0");
