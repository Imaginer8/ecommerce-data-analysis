"""
用户分群分析脚本
功能: 使用K-Means聚类对用户进行分群,生成用户画像
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import os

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

output_dir = 'output/clustering_charts'
os.makedirs(output_dir, exist_ok=True)

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def save_chart(filename, dpi=150):
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=dpi, bbox_inches='tight')
    plt.close()
    print(f"✅ 图表已保存: {filepath}")

def user_clustering(engine):
    """用户分群分析"""
    print("="*70)
    print("用户分群分析(K-Means聚类)")
    print("="*70)
    
    # 1. 获取用户特征数据
    print("\n【步骤1】获取用户特征数据...")
    
    query = """
    SELECT 
        user_id,
        total_events,
        view_count,
        cart_count,
        purchase_count,
        purchase_rate,
        total_spend,
        active_days,
        unique_products,
        unique_brands
    FROM user_features
    WHERE total_spend > 0
    """
    
    df = pd.read_sql(text(query), engine)
    print(f"获取到 {len(df):,} 个有消费行为的用户")
    
    # 2. 数据预处理
    print("\n【步骤2】数据标准化...")
    
    features = ['total_events', 'purchase_count', 'purchase_rate', 
                'total_spend', 'active_days', 'unique_products']
    
    X = df[features].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 3. 确定最佳聚类数(肘部法则)
    print("\n【步骤3】计算最佳聚类数...")
    
    inertias = []
    k_range = range(2, 9)
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
        print(f"  K={k}: inertia={kmeans.inertia_:.2f}")
    
    plt.figure(figsize=(10, 6))
    plt.plot(k_range, inertias, marker='o', color='#2196F3', linewidth=2, markersize=8)
    plt.title('肘部法则 - 选择最佳聚类数', fontsize=14, fontweight='bold')
    plt.xlabel('聚类数K', fontsize=12)
    plt.ylabel('Inertia', fontsize=12)
    plt.grid(True, alpha=0.3)
    save_chart('01_elbow_method.png')
    
    # 4. 执行聚类(K=5)
    print("\n【步骤4】执行K-Means聚类(K=5)...")
    
    n_clusters = 5
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)
    
    print(f"✅ 聚类完成!")
    
    # 5. 分析各群组特征
    print("\n【步骤5】各群组特征分析...")
    
    cluster_summary = df.groupby('cluster').agg({
        'user_id': 'count',
        'total_events': 'mean',
        'purchase_count': 'mean',
        'purchase_rate': 'mean',
        'total_spend': 'mean',
        'active_days': 'mean',
        'unique_products': 'mean'
    }).rename(columns={'user_id': 'user_count'})
    
    cluster_summary['user_percentage'] = cluster_summary['user_count'] / cluster_summary['user_count'].sum() * 100
    
    print("\n群组摘要:")
    print(cluster_summary.round(2))
    
    # 6. 可视化群组特征
    print("\n【步骤6】生成可视化图表...")
    
    # 群组规模
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    
    axes[0,0].bar(cluster_summary.index, cluster_summary['user_count'], 
                  color=['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336'])
    axes[0,0].set_title('各群组用户数量', fontsize=14, fontweight='bold')
    axes[0,0].set_xlabel('群组')
    axes[0,0].set_ylabel('用户数')
    axes[0,0].grid(True, alpha=0.3)
    
    for i, v in enumerate(cluster_summary['user_count']):
        axes[0,0].text(i, v + 1000, f'{int(v):,}', ha='center', fontsize=10)
    
    # 平均消费
    axes[0,1].bar(cluster_summary.index, cluster_summary['total_spend'],
                  color=['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336'])
    axes[0,1].set_title('各群组平均消费金额', fontsize=14, fontweight='bold')
    axes[0,1].set_xlabel('群组')
    axes[0,1].set_ylabel('平均消费($)')
    axes[0,1].grid(True, alpha=0.3)
    
    # 购买次数
    axes[1,0].bar(cluster_summary.index, cluster_summary['purchase_count'],
                  color=['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336'])
    axes[1,0].set_title('各群组平均购买次数', fontsize=14, fontweight='bold')
    axes[1,0].set_xlabel('群组')
    axes[1,0].set_ylabel('购买次数')
    axes[1,0].grid(True, alpha=0.3)
    
    # 活跃天数
    axes[1,1].bar(cluster_summary.index, cluster_summary['active_days'],
                  color=['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336'])
    axes[1,1].set_title('各群组平均活跃天数', fontsize=14, fontweight='bold')
    axes[1,1].set_xlabel('群组')
    axes[1,1].set_ylabel('活跃天数')
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_chart('02_cluster_profiles.png')
    
    # 7. 特征雷达图
    print("\n【步骤7】生成雷达图...")
    
    from math import pi
    
    features_radar = ['total_events', 'purchase_count', 'total_spend', 'active_days', 'unique_products']
    
    cluster_radar = df.groupby('cluster')[features_radar].mean()
    
    for col in features_radar:
        cluster_radar[col] = (cluster_radar[col] - cluster_radar[col].min()) / (cluster_radar[col].max() - cluster_radar[col].min())
    
    angles = [n / len(features_radar) * 2 * pi for n in range(len(features_radar))]
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    colors = ['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336']
    for idx in cluster_radar.index:
        values = cluster_radar.loc[idx].tolist()
        values += values[:1]
        ax.plot(angles, values, marker='o', linewidth=2, color=colors[idx], label=f'群组{idx}')
        ax.fill(angles, values, alpha=0.1, color=colors[idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(features_radar, fontsize=11)
    ax.set_title('各群组特征雷达图', fontsize=16, fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    
    save_chart('03_cluster_radar.png')
    
    # 8. 保存分群结果到MySQL
    print("\n【步骤8】保存分群结果到MySQL...")
    
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS user_clusters"))
        conn.execute(text("""
            CREATE TABLE user_clusters (
                user_id BIGINT PRIMARY KEY,
                cluster INT COMMENT '所属群组',
                total_events INT,
                purchase_count INT,
                total_spend DECIMAL(10,2),
                active_days INT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
    
    df[['user_id', 'cluster', 'total_events', 'purchase_count', 'total_spend', 'active_days']].to_sql(
        'user_clusters', engine, if_exists='append', index=False, chunksize=10000
    )
    
    print(f"✅ 分群结果已保存到 user_clusters 表")
    
    print("\n" + "="*70)
    print("✅ 用户分群分析完成!")
    print("="*70)

def main():
    engine = get_engine()
    user_clustering(engine)

if __name__ == '__main__':
    main()
