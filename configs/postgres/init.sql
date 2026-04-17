-- Data Lake initialization SQL
-- Creates schemas for the different data layers

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS curated;
CREATE SCHEMA IF NOT EXISTS analytics;

COMMENT ON SCHEMA raw IS 'Raw ingested data — no transformations';
COMMENT ON SCHEMA staging IS 'Intermediate staging area for transformations';
COMMENT ON SCHEMA curated IS 'Clean, business-ready data';
COMMENT ON SCHEMA analytics IS 'Aggregated analytics and reporting tables';

-- Sample raw table for demonstration
CREATE TABLE IF NOT EXISTS raw.ingestion_log (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(255) NOT NULL,
    file_name VARCHAR(500),
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    record_count INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'pending'
);
