-- SQL script to add missing columns to Aurora DSQL
-- This adds the columns from migration 0003_stocktechnicaldata_adx_rating_and_more
-- Add MACD Line 1 column
ALTER TABLE postgres.api_stocktechnicaldata
ADD COLUMN IF NOT EXISTS macd_line_1 DECIMAL(20, 10) NULL;
-- Add MACD Line 2 column
ALTER TABLE postgres.api_stocktechnicaldata
ADD COLUMN IF NOT EXISTS macd_line_2 DECIMAL(20, 10) NULL;
-- Add ADX Rating column
ALTER TABLE postgres.api_stocktechnicaldata
ADD COLUMN IF NOT EXISTS adx_rating DECIMAL(10, 10) NULL;
-- Verify the columns were added
SELECT column_name,
    data_type,
    character_maximum_length,
    numeric_precision,
    numeric_scale
FROM information_schema.columns
WHERE table_schema = 'postgres'
    AND table_name = 'api_stocktechnicaldata'
    AND column_name IN ('macd_line_1', 'macd_line_2', 'adx_rating')
ORDER BY column_name;