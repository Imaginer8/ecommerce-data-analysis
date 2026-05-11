"""
数据清洗脚本
功能: 清洗电商数据,提取时间特征,创建干净的数据表
"""

import pandas as pd
from sqlalchemy import create_engine, text
import time

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',  # 修改为您的MySQL密码
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

def get_engine():
    """创建数据库连接"""
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def create_cleaned_table(engine):
    """创建清洗后的数据表"""
    print("\n【步骤1】创建清洗后的数据表...")
    
    drop_sql = "DROP TABLE IF EXISTS events_cleaned"
    
    create_sql = """
    CREATE TABLE events_cleaned (
        id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
        event_time DATETIME NOT NULL COMMENT '事件发生时间',
        event_type VARCHAR(20) NOT NULL COMMENT '事件类型',
        product_id BIGINT NOT NULL COMMENT '产品ID',
        category_id BIGINT COMMENT '类别ID',
        category_code VARCHAR(255) COMMENT '类别层级路径',
        brand VARCHAR(100) COMMENT '品牌名称',
        price DECIMAL(10,2) NOT NULL COMMENT '价格',
        user_id BIGINT NOT NULL COMMENT '用户ID',
        user_session VARCHAR(64) COMMENT '会话ID',
        
        -- 时间特征
        event_date DATE COMMENT '日期',
        event_hour TINYINT COMMENT '小时(0-23)',
        day_of_week TINYINT COMMENT '星期(0=周一,6=周日)',
        is_weekend TINYINT COMMENT '是否周末(1=是,0=否)',
        
        -- 标记字段
        is_zero_price TINYINT COMMENT '是否价格为0(1=是,0=否)',
        
        INDEX idx_user_id (user_id),
        INDEX idx_product_id (product_id),
        INDEX idx_event_date (event_date),
        INDEX idx_event_type (event_type),
        INDEX idx_brand (brand)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    COMMENT='清洗后的电商用户行为表'
    """
    
    with engine.begin() as conn:
        conn.execute(text(drop_sql))
        conn.execute(text(create_sql))
        conn.execute(text("COMMIT"))
    
    print("✅ 清洗表创建成功!")

def clean_and_insert_data(engine):
    """清洗数据并插入新表"""
    print("\n【步骤2】开始清洗数据...")
    
    start_time = time.time()
    
    # 使用SQL直接清洗和插入,效率更高
    insert_sql = """
    INSERT INTO events_cleaned (
        event_time, event_type, product_id, category_id, category_code, 
        brand, price, user_id, user_session,
        event_date, event_hour, day_of_week, is_weekend, is_zero_price
    )
    SELECT 
        event_time,
        event_type,
        product_id,
        category_id,
        category_code,
        CASE WHEN brand IS NULL OR brand = '' THEN 'Unknown' ELSE brand END as brand,
        price,
        user_id,
        user_session,
        DATE(event_time) as event_date,
        HOUR(event_time) as event_hour,
        DAYOFWEEK(event_time) - 2 as day_of_week,
        CASE WHEN DAYOFWEEK(event_time) IN (1, 7) THEN 1 ELSE 0 END as is_weekend,
        CASE WHEN price = 0 THEN 1 ELSE 0 END as is_zero_price
    FROM events
    """
    
    with engine.begin() as conn:
        conn.execute(text(insert_sql))
    
    elapsed = time.time() - start_time
    print(f"✅ 数据清洗完成! 耗时: {elapsed:.2f} 秒")

def verify_cleaned_data(engine):
    """验证清洗后的数据"""
    print("\n【步骤3】验证清洗结果...")
    
    # 1. 数据量对比
    print("\n数据量对比:")
    query = """
    SELECT 
        (SELECT COUNT(*) FROM events) as original_count,
        (SELECT COUNT(*) FROM events_cleaned) as cleaned_count,
        (SELECT COUNT(*) FROM events) - (SELECT COUNT(*) FROM events_cleaned) as removed_count
    """
    result = pd.read_sql(text(query), engine)
    row = result.iloc[0]
    print(f"原始数据: {row['original_count']:,} 条")
    print(f"清洗后:   {row['cleaned_count']:,} 条")
    print(f"删除重复: {row['removed_count']:,} 条")
    
    # 2. 缺失值检查
    print("\n清洗后缺失值统计:")
    query = """
    SELECT 
        COUNT(*) as total,
        COUNT(category_code) as cat_code,
        COUNT(brand) as brand,
        COUNT(user_session) as session,
        COUNT(CASE WHEN brand = 'Unknown' THEN 1 END) as unknown_brand
    FROM events_cleaned
    """
    result = pd.read_sql(text(query), engine)
    total = result['total'].iloc[0]
    print(f"category_code: {total - result['cat_code'].iloc[0]:,} ({(total - result['cat_code'].iloc[0])/total*100:.2f}%)")
    print(f"brand(含Unknown): {result['unknown_brand'].iloc[0]:,} ({result['unknown_brand'].iloc[0]/total*100:.2f}%)")
    print(f"user_session: {total - result['session'].iloc[0]:,} ({(total - result['session'].iloc[0])/total*100:.2f}%)")
    
    # 3. 时间特征验证
    print("\n时间特征示例:")
    query = """
    SELECT 
        event_time, event_date, event_hour, day_of_week, is_weekend
    FROM events_cleaned 
    LIMIT 5
    """
    result = pd.read_sql(text(query), engine)
    print(result.to_string(index=False))
    
    # 4. 价格为0标记
    print("\n价格为0标记:")
    query = """
    SELECT 
        is_zero_price,
        COUNT(*) as count
    FROM events_cleaned
    GROUP BY is_zero_price
    """
    result = pd.read_sql(text(query), engine)
    for _, row in result.iterrows():
        label = "价格为0" if row['is_zero_price'] == 1 else "价格>0"
        print(f"{label}: {row['count']:,}")
    
    print("\n" + "=" * 70)
    print("✅ 数据清洗流程全部完成!")
    print("=" * 70)

def main():
    """主函数"""
    print("=" * 70)
    print("电商数据清洗")
    print("=" * 70)
    
    engine = get_engine()
    
    # 创建清洗表
    create_cleaned_table(engine)
    
    # 清洗并插入数据
    clean_and_insert_data(engine)
    
    # 验证结果
    verify_cleaned_data(engine)

if __name__ == '__main__':
    main()
