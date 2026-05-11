"""
数据导入MySQL脚本
功能: 将电商行为数据CSV文件导入MySQL数据库
"""

import pandas as pd
import pymysql
from sqlalchemy import create_engine, text
import time
import os
import zipfile
import tempfile

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',  # 修改为您的MySQL密码
    'database': 'ecommerce_analysis',
    'charset': 'utf8mb4'
}

def get_csv_path(input_path):
    """获取CSV文件路径(自动处理ZIP)"""
    # 检查是否为zip文件
    try:
        with open(input_path, 'rb') as f:
            header = f.read(2)
            if header == b'PK':
                print("📦 检测到ZIP格式文件,正在解压...")
                zip_file = zipfile.ZipFile(input_path, 'r')
                csv_name = zip_file.namelist()[0]
                temp_dir = tempfile.gettempdir()
                temp_csv_path = os.path.join(temp_dir, csv_name)
                
                if not os.path.exists(temp_csv_path):
                    zip_file.extract(csv_name, temp_dir)
                    print(f"✅ 解压完成: {temp_csv_path}")
                
                return temp_csv_path
    except:
        pass
    
    return input_path

def create_table(engine):
    """创建数据表"""
    drop_table_sql = "DROP TABLE IF EXISTS events"
    
    create_table_sql = """
    CREATE TABLE events (
        event_time DATETIME NOT NULL COMMENT '事件发生时间',
        event_type VARCHAR(20) NOT NULL COMMENT '事件类型: view/cart/purchase/remove',
        product_id BIGINT NOT NULL COMMENT '产品ID',
        category_id BIGINT COMMENT '类别ID',
        category_code VARCHAR(255) COMMENT '类别层级路径',
        brand VARCHAR(100) COMMENT '品牌名称',
        price DECIMAL(10,2) NOT NULL COMMENT '价格(美元)',
        user_id BIGINT NOT NULL COMMENT '用户ID',
        user_session VARCHAR(64) COMMENT '会话ID',
        
        INDEX idx_user_id (user_id),
        INDEX idx_product_id (product_id),
        INDEX idx_event_time (event_time),
        INDEX idx_event_type (event_type),
        INDEX idx_user_session (user_session)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    COMMENT='电商用户行为事件表'
    """
    
    with engine.connect() as conn:
        conn.execute(text(drop_table_sql))
        conn.commit()
        conn.execute(text(create_table_sql))
        conn.commit()
    print("✅ 数据表创建成功!")

def import_data_in_chunks(csv_path, engine, chunksize=10000):
    """分块导入数据到MySQL"""
    print(f"📂 开始导入数据: {csv_path}")
    print(f"⚙️  分块大小: {chunksize} 行/块")
    
    start_time = time.time()
    total_rows = 0
    
    # 分块读取CSV并导入
    for chunk in pd.read_csv(csv_path, chunksize=chunksize, encoding='iso-8859-1'):
        # 数据类型转换
        chunk['event_time'] = pd.to_datetime(chunk['event_time'])
        chunk['price'] = chunk['price'].astype(float)
        
        # 导入MySQL(不使用method='multi'避免MySQL参数过多错误)
        chunk.to_sql(
            'events',
            con=engine,
            if_exists='append',
            index=False
        )
        
        total_rows += len(chunk)
        elapsed = time.time() - start_time
        print(f"✅ 已导入 {total_rows:,} 行, 耗时 {elapsed:.2f} 秒")
    
    total_time = time.time() - start_time
    print(f"\n🎉 数据导入完成!")
    print(f"📊 总行数: {total_rows:,}")
    print(f"⏱️  总耗时: {total_time:.2f} 秒 ({total_time/60:.2f} 分钟)")

def verify_data(engine):
    """验证导入数据"""
    print("\n🔍 验证数据...")
    
    queries = {
        "总记录数": "SELECT COUNT(*) as count FROM events",
        "事件类型分布": """
            SELECT event_type, COUNT(*) as count 
            FROM events 
            GROUP BY event_type
            ORDER BY count DESC
        """,
        "时间范围": """
            SELECT 
                MIN(event_time) as earliest,
                MAX(event_time) as latest
            FROM events
        """,
        "用户数": "SELECT COUNT(DISTINCT user_id) as user_count FROM events",
        "会话数": "SELECT COUNT(DISTINCT user_session) as session_count FROM events",
        "产品数": "SELECT COUNT(DISTINCT product_id) as product_count FROM events"
    }
    
    with engine.connect() as conn:
        for name, query in queries.items():
            result = conn.execute(text(query)).fetchall()
            print(f"\n{name}:")
            for row in result:
                print(f"  {row}")

def main():
    """主函数"""
    print("=" * 60)
    print("电商数据导入MySQL")
    print("=" * 60)
    
    # CSV文件路径
    csv_path = 'data/raw/2019-Oct.csv'
    
    if not os.path.exists(csv_path):
        print(f"❌ 文件不存在: {csv_path}")
        print("请确保已下载并解压数据文件")
        return
    
    # 处理ZIP文件
    actual_csv_path = get_csv_path(csv_path)
    
    # 创建数据库连接
    db_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    engine = create_engine(db_url)
    
    # 创建表
    create_table(engine)
    
    # 导入数据
    import_data_in_chunks(actual_csv_path, engine)
    
    # 验证数据
    verify_data(engine)
    
    print("\n" + "=" * 60)
    print("✅ 数据导入流程完成!")
    print("=" * 60)

if __name__ == '__main__':
    main()
