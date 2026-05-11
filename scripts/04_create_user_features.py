"""
用户行为特征表创建脚本
功能: 基于清洗后的数据,为每个用户生成行为特征
"""

import pandas as pd
from sqlalchemy import create_engine, text
import time

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def create_user_features(engine):
    """创建用户行为特征表"""
    print("=" * 70)
    print("创建用户行为特征表")
    print("=" * 70)
    
    # 1. 删除旧表
    print("\n【步骤1】创建用户特征表...")
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS user_features"))
    
    # 2. 创建表结构
    create_sql = """
    CREATE TABLE user_features (
        user_id BIGINT PRIMARY KEY COMMENT '用户ID',
        
        -- 行为计数
        total_events INT COMMENT '总行为数',
        view_count INT COMMENT '浏览次数',
        cart_count INT COMMENT '加购次数',
        purchase_count INT COMMENT '购买次数',
        
        -- 转化指标
        cart_rate DECIMAL(10,6) COMMENT '加购转化率(cart/总行为)',
        purchase_rate DECIMAL(10,6) COMMENT '购买转化率(purchase/总行为)',
        cart_to_purchase_rate DECIMAL(10,6) COMMENT '购买转化率(purchase/cart)',
        
        -- 消费指标
        total_spend DECIMAL(12,2) COMMENT '总消费金额',
        avg_order_value DECIMAL(10,2) COMMENT '平均订单金额',
        min_price DECIMAL(10,2) COMMENT '最低购买价格',
        max_price DECIMAL(10,2) COMMENT '最高购买价格',
        
        -- 时间特征
        first_active DATE COMMENT '首次活跃日期',
        last_active DATE COMMENT '最后活跃日期',
        active_days INT COMMENT '活跃天数',
        avg_events_per_day DECIMAL(8,2) COMMENT '日均行为次数',
        
        -- 品牌偏好
        unique_products INT COMMENT '浏览产品数',
        unique_brands INT COMMENT '浏览品牌数',
        favorite_brand VARCHAR(100) COMMENT '最常浏览品牌',
        
        INDEX idx_purchase_count (purchase_count),
        INDEX idx_total_spend (total_spend),
        INDEX idx_active_days (active_days)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    COMMENT='用户行为特征表'
    """
    
    with engine.begin() as conn:
        conn.execute(text(create_sql))
    
    print("✅ 用户特征表创建成功!")
    
    # 3. 插入数据
    print("\n【步骤2】计算并插入用户特征(这可能需要几分钟)...")
    start_time = time.time()
    
    insert_sql = """
    INSERT INTO user_features
    SELECT 
        e1.user_id,
        
        -- 行为计数
        COUNT(*) as total_events,
        SUM(CASE WHEN e1.event_type = 'view' THEN 1 ELSE 0 END) as view_count,
        SUM(CASE WHEN e1.event_type = 'cart' THEN 1 ELSE 0 END) as cart_count,
        SUM(CASE WHEN e1.event_type = 'purchase' THEN 1 ELSE 0 END) as purchase_count,
        
        -- 转化指标
        SUM(CASE WHEN e1.event_type = 'cart' THEN 1 ELSE 0 END) / COUNT(*) as cart_rate,
        SUM(CASE WHEN e1.event_type = 'purchase' THEN 1 ELSE 0 END) / COUNT(*) as purchase_rate,
        CASE 
            WHEN SUM(CASE WHEN e1.event_type = 'cart' THEN 1 ELSE 0 END) > 0 
            THEN SUM(CASE WHEN e1.event_type = 'purchase' THEN 1 ELSE 0 END) / SUM(CASE WHEN e1.event_type = 'cart' THEN 1 ELSE 0 END)
            ELSE 0 
        END as cart_to_purchase_rate,
        
        -- 消费指标
        SUM(CASE WHEN e1.event_type = 'purchase' THEN e1.price ELSE 0 END) as total_spend,
        AVG(CASE WHEN e1.event_type = 'purchase' THEN e1.price END) as avg_order_value,
        MIN(CASE WHEN e1.event_type = 'purchase' THEN e1.price END) as min_price,
        MAX(CASE WHEN e1.event_type = 'purchase' THEN e1.price END) as max_price,
        
        -- 时间特征
        MIN(e1.event_date) as first_active,
        MAX(e1.event_date) as last_active,
        COUNT(DISTINCT e1.event_date) as active_days,
        COUNT(*) / COUNT(DISTINCT e1.event_date) as avg_events_per_day,
        
        -- 品牌偏好
        COUNT(DISTINCT e1.product_id) as unique_products,
        COUNT(DISTINCT CASE WHEN e1.brand != 'Unknown' THEN e1.brand END) as unique_brands,
        NULL as favorite_brand
        
    FROM events_cleaned e1
    GROUP BY e1.user_id
    """
    
    with engine.begin() as conn:
        conn.execute(text(insert_sql))
    
    elapsed = time.time() - start_time
    print(f"✅ 用户特征计算完成! 耗时: {elapsed:.2f} 秒 ({elapsed/60:.2f} 分钟)")
    
    # 4. 验证结果
    print("\n【步骤3】验证用户特征...")
    
    queries = {
        "用户总数": "SELECT COUNT(*) FROM user_features",
        "平均行为次数": "SELECT ROUND(AVG(total_events), 2) FROM user_features",
        "平均购买转化率": "SELECT ROUND(AVG(purchase_rate) * 100, 2) FROM user_features",
        "平均消费金额": "SELECT ROUND(AVG(total_spend), 2) FROM user_features WHERE total_spend > 0",
        "平均活跃天数": "SELECT ROUND(AVG(active_days), 2) FROM user_features",
        "购买用户数": "SELECT COUNT(*) FROM user_features WHERE purchase_count > 0"
    }
    
    for name, query in queries.items():
        result = pd.read_sql(text(query), engine)
        value = result.iloc[0, 0]
        print(f"{name}: {value}")
    
    print("\n" + "=" * 70)
    print("✅ 用户行为特征表创建完成!")
    print("=" * 70)

def main():
    engine = get_engine()
    create_user_features(engine)

if __name__ == '__main__':
    main()
