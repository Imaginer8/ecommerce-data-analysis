"""
工具函数模块
提供数据库连接、数据清洗、可视化等通用函数
"""

import pandas as pd
import pymysql
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
import seaborn as sns

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',  # 修改为您的MySQL密码
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

def get_db_engine():
    """获取SQLAlchemy数据库引擎"""
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    return create_engine(db_url)

def get_db_connection():
    """获取pymysql数据库连接"""
    return pymysql.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        charset=DB_CONFIG['charset']
    )

def query_to_df(query, engine):
    """将SQL查询结果转换为DataFrame"""
    return pd.read_sql(text(query), engine)

def set_chinese_font():
    """设置matplotlib中文字体(Windows)"""
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
    plt.rcParams['axes.unicode_minus'] = False

def format_number(num):
    """格式化数字显示"""
    if num >= 1000000:
        return f'{num/1000000:.2f}M'
    elif num >= 1000:
        return f'{num/1000:.2f}K'
    else:
        return str(num)

def calculate_conversion_funnel(engine):
    """计算转化漏斗"""
    funnel_query = """
    SELECT 
        event_type,
        COUNT(DISTINCT user_id) as unique_users,
        COUNT(*) as total_events
    FROM events
    GROUP BY event_type
    ORDER BY 
        FIELD(event_type, 'view', 'cart', 'purchase', 'remove')
    """
    return query_to_df(funnel_query, engine)

def calculate_daily_metrics(engine, start_date=None, end_date=None):
    """计算每日核心指标"""
    date_filter = ""
    if start_date and end_date:
        date_filter = f"WHERE event_time BETWEEN '{start_date}' AND '{end_date}'"
    
    daily_query = f"""
    SELECT 
        DATE(event_time) as date,
        COUNT(DISTINCT user_id) as dau,
        COUNT(*) as total_events,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) as purchases,
        COUNT(DISTINCT user_session) as sessions
    FROM events
    {date_filter}
    GROUP BY DATE(event_time)
    ORDER BY date
    """
    return query_to_df(daily_query, engine)

def calculate_retention(engine, base_date, retention_days=7):
    """计算留存率(简化版)"""
    retention_query = f"""
    WITH base_users AS (
        SELECT DISTINCT user_id
        FROM events
        WHERE DATE(event_time) = '{base_date}'
    ),
    retained AS (
        SELECT 
            DATEDIFF(DATE(e.event_time), '{base_date}') as day_diff,
            COUNT(DISTINCT e.user_id) as retained_users
        FROM events e
        INNER JOIN base_users b ON e.user_id = b.user_id
        WHERE DATE(e.event_time) BETWEEN '{base_date}' 
            AND DATE_ADD('{base_date}', INTERVAL {retention_days} DAY)
        GROUP BY day_diff
    )
    SELECT * FROM retained
    ORDER BY day_diff
    """
    return query_to_df(retention_query, engine)
