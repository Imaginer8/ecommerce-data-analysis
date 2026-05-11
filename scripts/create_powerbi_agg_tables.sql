-- 为PowerBI创建聚合表(减小数据量)

USE ecommerce_analysis;

-- 表1: 每日汇总(仅31条记录)
DROP TABLE IF EXISTS agg_daily_stats;
CREATE TABLE agg_daily_stats AS
SELECT 
    event_date,
    DAYOFWEEK(event_date) as day_of_week,
    DAYNAME(event_date) as day_name,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    COUNT(DISTINCT user_id) as active_users,
    COUNT(DISTINCT user_session) as sessions
FROM events_cleaned
GROUP BY event_date;

-- 表2: 品类TOP50(约150条记录)
DROP TABLE IF EXISTS agg_category_top50;
CREATE TABLE agg_category_top50 AS
SELECT 
    SUBSTRING_INDEX(category_code, '.', 1) as main_category,
    category_code,
    event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(DISTINCT product_id) as unique_products,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    AVG(CASE WHEN event_type = 'purchase' THEN price END) as avg_price
FROM events_cleaned
WHERE category_code IS NOT NULL
GROUP BY main_category, category_code, event_type
ORDER BY revenue DESC
LIMIT 150;

-- 表3: 品牌TOP100(约300条记录)
DROP TABLE IF EXISTS agg_brand_top100;
CREATE TABLE agg_brand_top100 AS
SELECT 
    brand,
    event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
    AVG(price) as avg_price
FROM events_cleaned
WHERE brand != 'Unknown'
GROUP BY brand, event_type
ORDER BY revenue DESC
LIMIT 300;

-- 表4: 用户分群汇总(仅5条记录)
DROP TABLE IF EXISTS agg_cluster_summary;
CREATE TABLE agg_cluster_summary AS
SELECT 
    uc.cluster as user_segment,
    COUNT(*) as user_count,
    ROUND(AVG(uf.total_events), 2) as avg_events,
    ROUND(AVG(uf.purchase_count), 2) as avg_purchases,
    ROUND(AVG(uf.total_spend), 2) as avg_spend,
    ROUND(AVG(uf.active_days), 2) as avg_active_days,
    ROUND(AVG(uf.purchase_rate) * 100, 2) as avg_purchase_rate,
    ROUND(SUM(ucp.churn_probability) / COUNT(*) * 100, 2) as avg_churn_prob
FROM user_clusters uc
JOIN user_features uf ON uc.user_id = uf.user_id
LEFT JOIN user_churn_prediction ucp ON uc.user_id = ucp.user_id
GROUP BY uc.cluster;

-- 表5: 小时分布(24条记录)
DROP TABLE IF EXISTS agg_hourly_stats;
CREATE TABLE agg_hourly_stats AS
SELECT 
    event_hour,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases,
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue
FROM events_cleaned
GROUP BY event_hour;

-- 表6: 用户行为分布(抽样10万)
DROP TABLE IF EXISTS agg_user_distribution;
CREATE TABLE agg_user_distribution AS
SELECT 
    user_id,
    total_events,
    purchase_count,
    total_spend,
    active_days,
    purchase_rate,
    first_active,
    last_active
FROM user_features
ORDER BY RAND()
LIMIT 100000;

-- 显示结果
SELECT '✅ 聚合表创建完成!' as status;
SELECT 'agg_daily_stats' as table_name, COUNT(*) as row_count FROM agg_daily_stats
UNION ALL
SELECT 'agg_category_top50', COUNT(*) FROM agg_category_top50
UNION ALL
SELECT 'agg_brand_top100', COUNT(*) FROM agg_brand_top100
UNION ALL
SELECT 'agg_cluster_summary', COUNT(*) FROM agg_cluster_summary
UNION ALL
SELECT 'agg_hourly_stats', COUNT(*) FROM agg_hourly_stats
UNION ALL
SELECT 'agg_user_distribution', COUNT(*) FROM agg_user_distribution;
