"""
用户留存分析脚本(优化版)
功能: 计算留存率,绘制留存矩阵和留存曲线
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
import seaborn as sns
import os
import time

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

output_dir = 'output/retention_charts'
os.makedirs(output_dir, exist_ok=True)

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def save_chart(filename, dpi=150):
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=dpi, bbox_inches='tight')
    plt.close()
    print(f"✅ 图表已保存: {filepath}")

def cohort_retention_analysis(engine):
    """Cohort留存分析(优化版)"""
    print("="*70)
    print("用户留存分析(Cohort Analysis)")
    print("="*70)
    
    start_time = time.time()
    
    # 方法: 直接从user_features获取cohort_date,再聚合events_cleaned
    print("\n【步骤1】计算用户首次活跃后的留存数据...")
    
    # 用user_features的first_active作为cohort,直接聚合
    query = """
    SELECT 
        uf.first_active as cohort_date,
        DATEDIFF(ec.event_date, uf.first_active) as days_since_first,
        COUNT(DISTINCT uf.user_id) as active_users
    FROM events_cleaned ec
    JOIN user_features uf ON ec.user_id = uf.user_id
    WHERE DATEDIFF(ec.event_date, uf.first_active) BETWEEN 0 AND 30
    GROUP BY uf.first_active, DATEDIFF(ec.event_date, uf.first_active)
    ORDER BY uf.first_active, days_since_first
    """
    
    df = pd.read_sql(text(query), engine)
    print(f"获取到 {len(df)} 条Cohort数据")
    
    # 获取每个Cohort的初始用户数(day 0)
    cohort_sizes = df[df['days_since_first'] == 0].set_index('cohort_date')['active_users']
    
    # 计算留存率
    df['retention_rate'] = df.apply(
        lambda row: row['active_users'] / cohort_sizes.get(row['cohort_date'], 1) * 100,
        axis=1
    )
    
    elapsed = time.time() - start_time
    print(f"✅ 数据查询完成,耗时: {elapsed:.2f} 秒")
    
    # 生成留存矩阵
    print("\n【步骤2】生成留存矩阵...")
    
    pivot = df.pivot_table(
        index='cohort_date',
        columns='days_since_first',
        values='retention_rate'
    )
    
    # 只保留关键天数
    key_days = [d for d in [0, 1, 2, 3, 4, 5, 6, 7, 14, 21, 30] if d in pivot.columns]
    pivot = pivot[key_days].dropna(how='all')
    
    print("\n留存矩阵(%):")
    print(pivot.head(10).round(2))
    
    plt.figure(figsize=(14, 10))
    sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlOrRd', cbar_kws={'label': '留存率(%)'})
    plt.title('用户留存矩阵(Cohort Retention)', fontsize=16, fontweight='bold')
    plt.xlabel('距首次活跃天数', fontsize=12)
    plt.ylabel('Cohort(首次活跃日期)', fontsize=12)
    save_chart('01_cohort_retention_matrix.png')
    
    # 平均留存曲线
    print("\n【步骤3】计算平均留存曲线...")
    
    avg_retention = df.groupby('days_since_first')['retention_rate'].mean()
    
    key_days_print = [0, 1, 7, 14, 21, 30]
    print("\n平均留存率:")
    for day in key_days_print:
        if day in avg_retention.index:
            print(f"  第{day}天: {avg_retention[day]:.2f}%")
    
    plt.figure(figsize=(12, 6))
    plt.plot(avg_retention.index, avg_retention.values, marker='o', color='#2196F3', linewidth=2, markersize=6)
    plt.title('平均留存曲线', fontsize=16, fontweight='bold')
    plt.xlabel('距首次活跃天数', fontsize=12)
    plt.ylabel('留存率(%)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xlim(0, 30)
    save_chart('02_retention_curve.png')
    
    # Cohort对比
    print("\n【步骤4】不同Cohort留存对比...")
    
    pivot_line = df.pivot_table(
        index='cohort_date',
        columns='days_since_first',
        values='retention_rate'
    )
    
    plt.figure(figsize=(14, 8))
    for idx in pivot_line.index[:10]:
        plt.plot(pivot_line.columns, pivot_line.loc[idx], alpha=0.7, linewidth=1.5, label=str(idx)[:10])
    
    plt.title('不同Cohort留存曲线对比(前10组)', fontsize=16, fontweight='bold')
    plt.xlabel('距首次活跃天数', fontsize=12)
    plt.ylabel('留存率(%)', fontsize=12)
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.xlim(0, 30)
    plt.tight_layout()
    save_chart('03_cohort_comparison.png')
    
    total_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f"✅ 留存分析完成! 总耗时: {total_time:.2f} 秒 ({total_time/60:.2f} 分钟)")
    print(f"{'='*70}")

def main():
    engine = get_engine()
    cohort_retention_analysis(engine)

if __name__ == '__main__':
    main()
