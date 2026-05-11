-- 数据质量检查SQL
-- 请在MySQL中执行这些查询,或等待后续Python脚本自动执行

-- 1. 查看数据总量
SELECT COUNT(*) as total_rows FROM events;

-- 2. 各字段缺失值统计
SELECT 
    COUNT(*) as total_rows,
    COUNT(category_code) as category_code_not_null,
    COUNT(*) - COUNT(category_code) as category_code_null,
    COUNT(brand) as brand_not_null,
    COUNT(*) - COUNT(brand) as brand_null,
    COUNT(user_session) as user_session_not_null,
    COUNT(*) - COUNT(user_session) as user_session_null
FROM events;

-- 3. 事件类型分布
SELECT 
    event_type,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM events), 2) as percentage
FROM events
GROUP BY event_type
ORDER BY count DESC;

-- 4. 价格分布统计
SELECT 
    MIN(price) as min_price,
    AVG(price) as avg_price,
    MAX(price) as max_price,
    COUNT(CASE WHEN price = 0 THEN 1 END) as zero_price_count,
    COUNT(CASE WHEN price < 0 THEN 1 END) as negative_price_count
FROM events;

-- 5. 时间范围检查
SELECT 
    MIN(event_time) as earliest_time,
    MAX(event_time) as latest_time,
    COUNT(DISTINCT DATE(event_time)) as unique_days
FROM events;

-- 6. 用户行为统计(每个用户的平均事件数)
SELECT 
    ROUND(AVG(user_events), 2) as avg_events_per_user,
    MIN(user_events) as min_events,
    MAX(user_events) as max_events
FROM (
    SELECT user_id, COUNT(*) as user_events
    FROM events
    GROUP BY user_id
) user_stats;
