"""
数据质量检查脚本
功能: 检查MySQL中电商数据的质量情况,生成数据质量报告
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os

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

def check_data_quality(engine):
    """检查数据质量"""
    print("=" * 70)
    print("数据质量检查报告")
    print("=" * 70)
    
    # 1. 数据总量
    print("\n【1】数据总量")
    query = "SELECT COUNT(*) as total FROM events"
    result = pd.read_sql(text(query), engine)
    total = result['total'].iloc[0]
    print(f"总记录数: {total:,} 条")
    
    # 2. 缺失值统计
    print("\n【2】缺失值统计")
    query = """
    SELECT 
        COUNT(*) as total,
        COUNT(category_code) as cat_code,
        COUNT(brand) as brand,
        COUNT(user_session) as session
    FROM events
    """
    result = pd.read_sql(text(query), engine)
    total = result['total'].iloc[0]
    
    fields = {
        'category_code': result['cat_code'].iloc[0],
        'brand': result['brand'].iloc[0],
        'user_session': result['session'].iloc[0]
    }
    
    for field, not_null in fields.items():
        null_count = total - not_null
        null_pct = (null_count / total * 100) if total > 0 else 0
        print(f"{field:20s}: {null_count:>10,} ({null_pct:5.2f}%)")
    
    # 3. 事件类型分布
    print("\n【3】事件类型分布")
    query = """
    SELECT 
        event_type,
        COUNT(*) as count,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM events), 2) as percentage
    FROM events
    GROUP BY event_type
    ORDER BY count DESC
    """
    result = pd.read_sql(text(query), engine)
    for _, row in result.iterrows():
        print(f"{row['event_type']:15s}: {row['count']:>12,} ({row['percentage']}%)")
    
    # 4. 价格分布
    print("\n【4】价格分布")
    query = """
    SELECT 
        MIN(price) as min_price,
        MAX(price) as max_price,
        AVG(price) as avg_price,
        COUNT(CASE WHEN price = 0 THEN 1 END) as zero_count,
        COUNT(CASE WHEN price < 10 THEN 1 END) as lt_10_count
    FROM events
    """
    result = pd.read_sql(text(query), engine)
    print(f"价格范围: ${result['min_price'].iloc[0]:.2f} - ${result['max_price'].iloc[0]:.2f}")
    print(f"平均价格: ${result['avg_price'].iloc[0]:.2f}")
    print(f"价格为0的记录: {result['zero_count'].iloc[0]:,}")
    print(f"价格<10的记录: {result['lt_10_count'].iloc[0]:,}")
    
    # 5. 时间范围
    print("\n【5】时间范围")
    query = """
    SELECT 
        MIN(event_time) as earliest,
        MAX(event_time) as latest,
        COUNT(DISTINCT DATE(event_time)) as days
    FROM events
    """
    result = pd.read_sql(text(query), engine)
    print(f"最早时间: {result['earliest'].iloc[0]}")
    print(f"最晚时间: {result['latest'].iloc[0]}")
    print(f"覆盖天数: {result['days'].iloc[0]} 天")
    
    # 6. 用户行为统计
    print("\n【6】用户行为统计")
    query = """
    SELECT 
        COUNT(DISTINCT user_id) as user_count,
        COUNT(DISTINCT user_session) as session_count,
        COUNT(DISTINCT product_id) as product_count
    FROM events
    """
    result = pd.read_sql(text(query), engine)
    print(f"独立用户数: {result['user_count'].iloc[0]:,}")
    print(f"独立会话数: {result['session_count'].iloc[0]:,}")
    print(f"独立产品数: {result['product_count'].iloc[0]:,}")
    
    # 7. 用户平均事件数
    print("\n【7】用户平均行为频次")
    query = """
    SELECT 
        ROUND(AVG(user_events), 2) as avg_events,
        MIN(user_events) as min_events,
        MAX(user_events) as max_events,
        ROUND(STDDEV(user_events), 2) as std_events
    FROM (
        SELECT user_id, COUNT(*) as user_events
        FROM events
        GROUP BY user_id
    ) t
    """
    result = pd.read_sql(text(query), engine)
    print(f"平均每个用户: {result['avg_events'].iloc[0]:.2f} 次行为")
    print(f"最少: {result['min_events'].iloc[0]} 次")
    print(f"最多: {result['max_events'].iloc[0]:,} 次")
    
    # 8. 重复数据检查
    print("\n【8】重复数据检查")
    query = """
    SELECT COUNT(*) as total,
           COUNT(DISTINCT CONCAT(event_time, event_type, product_id, user_id, user_session)) as unique_rows
    FROM events
    """
    result = pd.read_sql(text(query), engine)
    total = result['total'].iloc[0]
    unique = result['unique_rows'].iloc[0]
    print(f"总记录: {total:,}")
    print(f"唯一记录: {unique:,}")
    print(f"可能重复: {total - unique:,} 条")
    
    print("\n" + "=" * 70)
    print("✅ 数据质量检查完成!")
    print("=" * 70)

def main():
    """主函数"""
    engine = get_engine()
    check_data_quality(engine)

if __name__ == '__main__':
    main()
