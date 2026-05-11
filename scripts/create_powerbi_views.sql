-- 为PowerBI创建视图,方便数据连接

USE ecommerce_analysis;

-- 视图1: 每日销售概览
CREATE OR REPLACE VIEW v_daily_summary AS
SELECT 
    event_date,
    DAYOFWEEK(event_date) as day_of_week,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    COUNT(DISTINCT user_id) as active_users,
    COUNT(DISTINCT user_session) as sessions
FROM events_cleaned
GROUP BY event_date;

-- 视图2: 品类销售分析
CREATE OR REPLACE VIEW v_category_sales AS
SELECT 
    category_code,
    SUBSTRING_INDEX(category_code, '.', 1) as main_category,
    event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(DISTINCT product_id) as unique_products,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    AVG(CASE WHEN event_type = 'purchase' THEN price END) as avg_price
FROM events_cleaned
WHERE category_code IS NOT NULL
GROUP BY category_code, main_category, event_type;

-- 视图3: 品牌销售分析
CREATE OR REPLACE VIEW v_brand_sales AS
SELECT 
    brand,
    event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    AVG(price) as avg_price
FROM events_cleaned
GROUP BY brand, event_type;

-- 视图4: 用户分群分析
CREATE OR REPLACE VIEW v_user_analysis AS
SELECT 
    uf.user_id,
    uf.total_events,
    uf.view_count,
    uf.cart_count,
    uf.purchase_count,
    uf.purchase_rate,
    uf.total_spend,
    uf.active_days,
    uf.first_active,
    uf.last_active,
    uc.cluster as user_segment,
    ucp.churn_probability,
    ucp.predicted_churn
FROM user_features uf
LEFT JOIN user_clusters uc ON uf.user_id = uc.user_id
LEFT JOIN user_churn_prediction ucp ON uf.user_id = ucp.user_id;

SELECT '✅ PowerBI视图创建完成!' as status;
