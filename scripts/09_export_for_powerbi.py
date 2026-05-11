"""
导出PowerBI数据脚本(优化版)
功能: 将MySQL数据导出为CSV,供PowerBI使用
优化: 避免COUNT(DISTINCT),减少MySQL临时表使用
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

output_dir = 'output/powerbi_data'
os.makedirs(output_dir, exist_ok=True)

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def export_csv(query, filename, engine):
    df = pd.read_sql(text(query), engine)
    filepath = os.path.join(output_dir, filename)
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    file_size = os.path.getsize(filepath) / 1024
    print(f"✅ {filename}: {len(df):,} 条, {file_size:.1f} KB")

def main():
    print("="*70)
    print("导出PowerBI数据(优化版)")
    print("="*70)
    
    engine = get_engine()
    
    print("\n【1】每日销售统计...")
    export_csv("""
        SELECT 
            event_date,
            COUNT(*) as total_events,
            SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
            AVG(CASE WHEN event_type = 'purchase' THEN price END) as avg_price
        FROM events_cleaned
        GROUP BY event_date
        ORDER BY event_date
    """, "01_daily_stats.csv", engine)
    
    print("\n【2】品类销售统计...")
    export_csv("""
        SELECT 
            SUBSTRING_INDEX(category_code, '.', 1) as main_category,
            COUNT(*) as event_count,
            SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
            AVG(CASE WHEN event_type = 'purchase' THEN price END) as avg_price,
            SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
            SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
            SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases
        FROM events_cleaned
        WHERE category_code IS NOT NULL
        GROUP BY main_category
        ORDER BY revenue DESC
        LIMIT 50
    """, "02_category_sales.csv", engine)
    
    print("\n【3】品牌销售统计...")
    export_csv("""
        SELECT 
            brand,
            COUNT(*) as event_count,
            SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue,
            AVG(price) as avg_price,
            SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases
        FROM events_cleaned
        WHERE brand != 'Unknown'
        GROUP BY brand
        ORDER BY revenue DESC
        LIMIT 100
    """, "03_brand_sales.csv", engine)
    
    print("\n【4】用户分群汇总...")
    export_csv("""
        SELECT 
            uc.cluster as user_segment,
            COUNT(*) as user_count,
            ROUND(AVG(uf.total_events), 2) as avg_events,
            ROUND(AVG(uf.purchase_count), 2) as avg_purchases,
            ROUND(AVG(uf.total_spend), 2) as avg_spend,
            ROUND(AVG(uf.active_days), 2) as avg_active_days,
            ROUND(AVG(uf.purchase_rate) * 100, 2) as avg_purchase_rate
        FROM user_clusters uc
        JOIN user_features uf ON uc.user_id = uf.user_id
        GROUP BY uc.cluster
    """, "04_cluster_summary.csv", engine)
    
    print("\n【5】小时分布统计...")
    export_csv("""
        SELECT 
            event_hour,
            COUNT(*) as total_events,
            SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) as revenue
        FROM events_cleaned
        GROUP BY event_hour
    """, "05_hourly_stats.csv", engine)
    
    print("\n【6】用户行为分布(抽样5万)...")
    export_csv("""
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
        LIMIT 50000
    """, "06_user_distribution.csv", engine)
    
    print("\n" + "="*70)
    print(f"✅ 所有数据已导出至: {output_dir}/")
    print("="*70)

if __name__ == '__main__':
    main()
