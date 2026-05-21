-- Drop existing tables/views
DROP MATERIALIZED VIEW IF EXISTS mv_price_volatility_scorecard;
DROP VIEW IF EXISTS v_competitor_benchmark;
DROP TABLE IF EXISTS competitor_prices;

-- Create Raw Prices table
CREATE TABLE competitor_prices (
    id SERIAL PRIMARY KEY,
    hotel_name VARCHAR(255) NOT NULL,
    is_subject_hotel BOOLEAN DEFAULT FALSE, -- TRUE = our hotel, FALSE = competitor
    date DATE NOT NULL,
    room_type VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    inventory_count INT DEFAULT 10,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_hotel_rate_day UNIQUE(hotel_name, date, room_type)
);

-- Indexing for analytic speed
CREATE INDEX idx_hotel_date ON competitor_prices(hotel_name, date);
CREATE INDEX idx_room_date ON competitor_prices(room_type, date);

-- 1. View: Competitor Benchmarking Index (Median/Average Pricing benchmark)
CREATE VIEW v_competitor_benchmark AS
WITH competitor_stats AS (
    SELECT 
        date,
        room_type,
        AVG(price) AS avg_competitor_price,
        MIN(price) AS min_competitor_price,
        MAX(price) AS max_competitor_price
    FROM competitor_prices
    WHERE is_subject_hotel = FALSE
    GROUP BY date, room_type
),
subject_hotel_pricing AS (
    SELECT 
        date,
        room_type,
        price AS subject_price
    FROM competitor_prices
    WHERE is_subject_hotel = TRUE
)
SELECT 
    s.date,
    s.room_type,
    s.subject_price,
    ROUND(c.avg_competitor_price, 2) AS avg_competitor_price,
    ROUND(c.min_competitor_price, 2) AS min_competitor_price,
    ROUND(c.max_competitor_price, 2) AS max_competitor_price,
    -- Benchmarking Ratio (Subject Price / Avg Competitor Price). Index > 1.0 means we are priced higher.
    ROUND(s.subject_price / c.avg_competitor_price, 3) AS price_index_ratio
FROM subject_hotel_pricing s
JOIN competitor_stats c ON s.date = c.date AND s.room_type = c.room_type;

-- 2. Materialized View: 7-Day Rolling Price Volatility and Inventory Scorecard
CREATE MATERIALIZED VIEW mv_price_volatility_scorecard AS
WITH price_changes AS (
    SELECT 
        hotel_name,
        date,
        room_type,
        price,
        inventory_count,
        -- Fetch previous day's price using LAG() window function
        LAG(price, 1) OVER (PARTITION BY hotel_name, room_type ORDER BY date) AS prev_day_price
    FROM competitor_prices
),
volatility_calc AS (
    SELECT 
        hotel_name,
        date,
        room_type,
        price,
        inventory_count,
        prev_day_price,
        ROUND(price - prev_day_price, 2) AS absolute_change,
        ROUND(((price - prev_day_price) / prev_day_price) * 100.0, 2) AS percent_change,
        -- Calculate rolling 7-day standard deviation of prices to measure volatility
        STDDEV(price) OVER (
            PARTITION BY hotel_name, room_type 
            ORDER BY date 
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS rolling_7d_volatility,
        -- Calculate rolling 7-day average price
        AVG(price) OVER (
            PARTITION BY hotel_name, room_type 
            ORDER BY date 
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS rolling_7d_avg_price
    FROM price_changes
)
SELECT 
    hotel_name,
    date,
    room_type,
    price,
    inventory_count,
    COALESCE(percent_change, 0.0) AS daily_price_change_percent,
    ROUND(COALESCE(rolling_7d_volatility, 0.0), 2) AS price_volatility_score,
    ROUND(rolling_7d_avg_price, 2) AS rolling_avg_price,
    -- Determine volatility rank relative to other hotels on the same date and room type
    DENSE_RANK() OVER (
        PARTITION BY date, room_type 
        ORDER BY COALESCE(rolling_7d_volatility, 0.0) DESC
    ) AS volatility_rank
FROM volatility_calc;

-- Auto-refresh index setup for Materialized View
CREATE UNIQUE INDEX idx_mv_volatility_unique ON mv_price_volatility_scorecard(hotel_name, date, room_type);
