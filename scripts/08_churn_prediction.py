"""
用户流失预测模型
功能: 使用机器学习预测用户是否会流失
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix, roc_curve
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

output_dir = 'output/ml_charts'
os.makedirs(output_dir, exist_ok=True)

def get_engine():
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def save_chart(filename, dpi=150):
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=dpi, bbox_inches='tight')
    plt.close()
    print(f"✅ 图表已保存: {filepath}")

def churn_prediction(engine):
    """用户流失预测"""
    print("="*70)
    print("用户流失预测模型")
    print("="*70)
    
    # 1. 获取数据
    print("\n【步骤1】获取用户数据...")
    
    query = """
    SELECT 
        user_id,
        total_events,
        view_count,
        cart_count,
        purchase_count,
        cart_rate,
        purchase_rate,
        total_spend,
        active_days,
        avg_events_per_day,
        unique_products,
        unique_brands,
        DATEDIFF('2019-10-31', last_active) as days_since_last_active,
        DATEDIFF(last_active, first_active) as user_lifespan
    FROM user_features
    """
    
    df = pd.read_sql(text(query), engine)
    print(f"获取到 {len(df):,} 个用户")
    
    # 2. 定义流失标签
    print("\n【步骤2】定义流失标签...")
    print("流失定义: 最后活跃距期末>15天 且 购买次数<=1")
    
    df['is_churn'] = ((df['days_since_last_active'] > 15) & (df['purchase_count'] <= 1)).astype(int)
    
    churn_rate = df['is_churn'].mean() * 100
    print(f"流失用户: {df['is_churn'].sum():,} ({churn_rate:.2f}%)")
    print(f"留存用户: {(df['is_churn']==0).sum():,} ({100-churn_rate:.2f}%)")
    
    # 3. 特征工程
    print("\n【步骤3】准备特征...")
    
    feature_cols = [
        'total_events', 'view_count', 'cart_count', 'purchase_count',
        'cart_rate', 'purchase_rate', 'total_spend', 'active_days',
        'avg_events_per_day', 'unique_products', 'unique_brands',
        'days_since_last_active', 'user_lifespan'
    ]
    
    X = df[feature_cols].fillna(0)
    y = df['is_churn']
    
    # 4. 划分训练集和测试集
    print("\n【步骤4】划分数据集...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    
    print(f"训练集: {len(X_train):,}")
    print(f"测试集: {len(X_test):,}")
    
    # 5. 训练随机森林模型
    print("\n【步骤5】训练随机森林模型...")
    
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    
    y_pred = rf_model.predict(X_test)
    y_prob = rf_model.predict_proba(X_test)[:, 1]
    
    print("\n模型评估:")
    print(classification_report(y_test, y_pred))
    
    roc_auc = roc_auc_score(y_test, y_prob)
    print(f"ROC-AUC: {roc_auc:.4f}")
    
    # 6. 特征重要性
    print("\n【步骤6】特征重要性分析...")
    
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(feature_importance)
    
    plt.figure(figsize=(12, 8))
    sns.barplot(data=feature_importance, x='importance', y='feature', palette='viridis')
    plt.title('随机森林 - 特征重要性', fontsize=14, fontweight='bold')
    plt.xlabel('重要性')
    plt.ylabel('特征')
    save_chart('01_feature_importance.png')
    
    # 7. ROC曲线
    print("\n【步骤7】绘制ROC曲线...")
    
    fpr, tpr, thresholds = roc_curve(y_test, y_prob)
    
    plt.figure(figsize=(10, 8))
    plt.plot(fpr, tpr, color='#2196F3', lw=2, label=f'Random Forest (AUC = {roc_auc:.4f})')
    plt.plot([0, 1], [0, 1], color='gray', lw=2, linestyle='--', label='Random Guess')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title('ROC曲线', fontsize=14, fontweight='bold')
    plt.legend(loc='lower right', fontsize=12)
    plt.grid(True, alpha=0.3)
    save_chart('02_roc_curve.png')
    
    # 8. 混淆矩阵
    print("\n【步骤8】绘制混淆矩阵...")
    
    cm = confusion_matrix(y_test, y_pred)
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                xticklabels=['留存', '流失'], yticklabels=['留存', '流失'])
    plt.title('混淆矩阵', fontsize=14, fontweight='bold')
    plt.xlabel('预测', fontsize=12)
    plt.ylabel('实际', fontsize=12)
    save_chart('03_confusion_matrix.png')
    
    # 9. 训练逻辑回归对比
    print("\n【步骤9】训练逻辑回归模型(对比)...")
    
    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train, y_train)
    
    lr_prob = lr_model.predict_proba(X_test)[:, 1]
    lr_auc = roc_auc_score(y_test, lr_prob)
    print(f"逻辑回归 ROC-AUC: {lr_auc:.4f}")
    
    # 10. 保存预测结果
    print("\n【步骤10】保存预测结果到MySQL...")
    
    df['churn_probability'] = rf_model.predict_proba(X)[:, 1]
    df['predicted_churn'] = rf_model.predict(X)
    
    print("正在写入MySQL(分批插入)...")
    
    result_df = df[['user_id', 'churn_probability', 'predicted_churn']]
    result_df.to_sql(
        'user_churn_prediction', engine, if_exists='replace', index=False, chunksize=10000
    )
    
    print("✅ 预测结果已保存!")
    
    print("\n" + "="*70)
    print("✅ 用户流失预测完成!")
    print(f"模型性能: ROC-AUC = {roc_auc:.4f}")
    print("="*70)

def main():
    engine = get_engine()
    churn_prediction(engine)

if __name__ == '__main__':
    main()
