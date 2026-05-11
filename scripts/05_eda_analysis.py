"""
探索性数据分析(EDA)脚本
功能: 对电商数据进行描述性统计和可视化分析
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

# 创建输出目录
output_dir = 'output/eda_charts'
os.makedirs(output_dir, exist_ok=True)

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def save_chart(filename, dpi=150):
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=dpi, bbox_inches='tight')
    plt.close()
    print(f"✅ 图表已保存: {filepath}")

def analyze_daily_trend(engine):
    """分析每日趋势"""
    print("\n" + "="*70)
    print("【1】每日行为趋势分析")
    print("="*70)
    
    query = """
    SELECT 
        event_date,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases
    FROM events_cleaned
    GROUP BY event_date
    ORDER BY event_date
    """
    
    df = pd.read_sql(text(query), engine)
    print(f"\n时间范围: {df['event_date'].min()} 至 {df['event_date'].max()}")
    print(f"平均每日浏览量: {df['views'].mean():,.0f}")
    print(f"平均每日加购数: {df['carts'].mean():,.0f}")
    print(f"平均每日购买数: {df['purchases'].mean():,.0f}")
    
    # 绘制趋势图
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    axes[0].plot(df['event_date'], df['views'], label='浏览次数', color='#2196F3', linewidth=1.5)
    axes[0].plot(df['event_date'], df['purchases'], label='购买次数', color='#4CAF50', linewidth=1.5)
    axes[0].set_title('每日浏览与购买趋势', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('次数')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    axes[1].plot(df['event_date'], df['purchases'] / df['views'] * 100, label='转化率', color='#FF5722', linewidth=1.5)
    axes[1].set_title('每日转化率趋势', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('转化率(%)')
    axes[1].set_xlabel('日期')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('01_daily_trend.png')

def analyze_hourly_pattern(engine):
    """分析小时分布"""
    print("\n" + "="*70)
    print("【2】用户活跃时段分析")
    print("="*70)
    
    query = """
    SELECT 
        event_hour,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases
    FROM events_cleaned
    GROUP BY event_hour
    ORDER BY event_hour
    """
    
    df = pd.read_sql(text(query), engine)
    df['conversion_rate'] = df['purchases'] / df['views'] * 100
    
    print("\n各时段转化率:")
    peak_hour = df.loc[df['conversion_rate'].idxmax()]
    print(f"最高转化率时段: {int(peak_hour['event_hour'])}:00 ({peak_hour['conversion_rate']:.2f}%)")
    
    # 绘制小时分布
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    x = range(24)
    axes[0].bar(x, df['views'], alpha=0.7, color='#2196F3', label='浏览次数')
    axes[0].bar(x, df['purchases'], alpha=0.7, color='#4CAF50', label='购买次数')
    axes[0].set_title('24小时行为分布', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('次数')
    axes[0].set_xticks(x)
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    axes[1].plot(df['event_hour'], df['conversion_rate'], marker='o', color='#FF5722', linewidth=2)
    axes[1].set_title('24小时转化率变化', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('转化率(%)')
    axes[1].set_xlabel('小时')
    axes[1].set_xticks(x)
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('02_hourly_pattern.png')

def analyze_weekday_pattern(engine):
    """分析星期分布"""
    print("\n" + "="*70)
    print("【3】星期分布分析")
    print("="*70)
    
    query = """
    SELECT 
        day_of_week,
        COUNT(*) as total,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases
    FROM events_cleaned
    GROUP BY day_of_week
    ORDER BY day_of_week
    """
    
    df = pd.read_sql(text(query), engine)
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    df['weekday_name'] = df['day_of_week'].apply(lambda x: weekday_names[int(x)])
    df['conversion_rate'] = df['purchases'] / df['total'] * 100
    
    print("\n各星期转化率:")
    for _, row in df.iterrows():
        print(f"  {row['weekday_name']}: {row['conversion_rate']:.2f}%")
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    axes[0].bar(df['weekday_name'], df['total'], color='#2196F3', alpha=0.7)
    axes[0].set_title('每日行为总量分布', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('总次数')
    axes[0].grid(True, alpha=0.3)
    
    axes[1].bar(df['weekday_name'], df['conversion_rate'], color='#4CAF50', alpha=0.7)
    axes[1].set_title('每日转化率分布', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('转化率(%)')
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('03_weekday_pattern.png')

def analyze_user_distribution(engine):
    """分析用户行为分布"""
    print("\n" + "="*70)
    print("【4】用户行为分布分析")
    print("="*70)
    
    query = """
    SELECT 
        total_events,
        purchase_count,
        total_spend,
        active_days
    FROM user_features
    ORDER BY total_events
    LIMIT 1000000
    """
    
    df = pd.read_sql(text(query), engine)
    
    print(f"\n用户行为统计(抽样100万):")
    print(f"  平均行为次数: {df['total_events'].mean():.2f}")
    print(f"  中位数: {df['total_events'].median():.0f}")
    print(f"  有购买行为用户: {(df['purchase_count'] > 0).sum()} ({(df['purchase_count'] > 0).mean()*100:.2f}%)")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    df[df['total_events'] <= 100]['total_events'].hist(bins=50, ax=axes[0,0], color='#2196F3', edgecolor='black')
    axes[0,0].set_title('用户行为次数分布(≤100次)', fontsize=12, fontweight='bold')
    axes[0,0].set_xlabel('次数')
    axes[0,0].set_ylabel('用户数')
    axes[0,0].grid(True, alpha=0.3)
    
    df[df['purchase_count'] > 0]['purchase_count'].hist(bins=50, ax=axes[0,1], color='#4CAF50', edgecolor='black')
    axes[0,1].set_title('购买用户购买次数分布', fontsize=12, fontweight='bold')
    axes[0,1].set_xlabel('购买次数')
    axes[0,1].set_ylabel('用户数')
    axes[0,1].grid(True, alpha=0.3)
    
    df[df['total_spend'] > 0]['total_spend'].hist(bins=50, ax=axes[1,0], color='#FF5722', edgecolor='black')
    axes[1,0].set_title('用户总消费分布', fontsize=12, fontweight='bold')
    axes[1,0].set_xlabel('消费金额($)')
    axes[1,0].set_ylabel('用户数')
    axes[1,0].grid(True, alpha=0.3)
    
    df['active_days'].hist(bins=31, ax=axes[1,1], color='#9C27B0', edgecolor='black')
    axes[1,1].set_title('用户活跃天数分布', fontsize=12, fontweight='bold')
    axes[1,1].set_xlabel('活跃天数')
    axes[1,1].set_ylabel('用户数')
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('04_user_distribution.png')

def analyze_price_distribution(engine):
    """分析价格分布"""
    print("\n" + "="*70)
    print("【5】价格分析")
    print("="*70)
    
    query = """
    SELECT price, event_type
    FROM events_cleaned
    WHERE price > 0 AND price <= 1000
    ORDER BY RAND()
    LIMIT 500000
    """
    
    df = pd.read_sql(text(query), engine)
    
    print(f"\n价格统计(抽样50万):")
    print(f"  平均价格: ${df['price'].mean():.2f}")
    print(f"  中位数: ${df['price'].median():.2f}")
    print(f"  最高价: ${df['price'].max():.2f}")
    
    views = df[df['event_type'] == 'view']['price']
    purchases = df[df['event_type'] == 'purchase']['price']
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    axes[0].hist(views, bins=100, color='#2196F3', alpha=0.7, edgecolor='black')
    axes[0].set_title('浏览商品价格分布', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('价格($)')
    axes[0].set_ylabel('次数')
    axes[0].set_xlim(0, 500)
    axes[0].grid(True, alpha=0.3)
    
    axes[1].hist(purchases, bins=100, color='#4CAF50', alpha=0.7, edgecolor='black')
    axes[1].set_title('购买商品价格分布', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('价格($)')
    axes[1].set_ylabel('次数')
    axes[1].set_xlim(0, 500)
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('05_price_distribution.png')

def analyze_funnel(engine):
    """分析转化漏斗"""
    print("\n" + "="*70)
    print("【6】转化漏斗分析")
    print("="*70)
    
    query = """
    SELECT 
        event_type,
        COUNT(*) as count,
        COUNT(DISTINCT user_id) as users,
        COUNT(DISTINCT user_session) as sessions
    FROM events_cleaned
    GROUP BY event_type
    ORDER BY count DESC
    """
    
    df = pd.read_sql(text(query), engine)
    print(df.to_string(index=False))
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#2196F3', '#FF9800', '#4CAF50']
    bars = ax.barh(df['event_type'][::-1], df['count'][::-1], color=colors[::-1], height=0.5)
    
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 100000, bar.get_y() + bar.get_height()/2, 
                f'{int(width):,}', ha='left', va='center', fontsize=12)
    
    ax.set_title('行为转化漏斗', fontsize=14, fontweight='bold')
    ax.set_xlabel('次数')
    ax.grid(True, alpha=0.3, axis='x')
    
    plt.tight_layout()
    save_chart('06_funnel.png')

def main():
    print("="*70)
    print("探索性数据分析(EDA)")
    print("="*70)
    
    engine = get_engine()
    
    analyze_daily_trend(engine)
    analyze_hourly_pattern(engine)
    analyze_weekday_pattern(engine)
    analyze_user_distribution(engine)
    analyze_price_distribution(engine)
    analyze_funnel(engine)
    
    print("\n" + "="*70)
    print("✅ EDA分析完成! 所有图表已保存至 output/eda_charts/")
    print("="*70)

if __name__ == '__main__':
    main()
