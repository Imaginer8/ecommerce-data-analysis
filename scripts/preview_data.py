"""
数据预览脚本
功能: 快速预览电商行为数据集的基本信息
"""

import pandas as pd
import os
import zipfile
import tempfile

def extract_csv_from_zip(zip_path):
    """从zip文件中提取CSV到临时文件"""
    print("📦 检测到ZIP格式文件,正在解压...")
    zip_file = zipfile.ZipFile(zip_path, 'r')
    
    # 获取压缩包内的文件名
    csv_name = zip_file.namelist()[0]
    print(f"📄 压缩包内文件: {csv_name}")
    
    # 提取到临时文件
    temp_dir = tempfile.gettempdir()
    temp_csv_path = os.path.join(temp_dir, csv_name)
    
    if not os.path.exists(temp_csv_path):
        zip_file.extract(csv_name, temp_dir)
        print(f"✅ 解压完成: {temp_csv_path}")
    
    return temp_csv_path

def preview_data(csv_path, nrows=100000):
    """预览数据基本信息"""
    print("=" * 60)
    print("数据集快速预览")
    print("=" * 60)
    
    if not os.path.exists(csv_path):
        print(f"❌ 文件不存在: {csv_path}")
        return
    
    # 检查是否为zip文件
    actual_csv_path = csv_path
    is_zip = False
    
    try:
        with open(csv_path, 'rb') as f:
            header = f.read(2)
            if header == b'PK':
                is_zip = True
                actual_csv_path = extract_csv_from_zip(csv_path)
    except:
        pass
    
    # 获取文件大小
    file_size = os.path.getsize(csv_path) / (1024 * 1024)  # MB
    print(f"\n📁 文件路径: {csv_path}")
    print(f"📦 文件大小: {file_size:.2f} MB")
    
    # 读取数据(仅前n行)
    print(f"\n📖 正在读取前 {nrows:,} 行...")
    
    # 尝试不同编码
    encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
    df = None
    
    for encoding in encodings:
        try:
            df = pd.read_csv(actual_csv_path, nrows=nrows, encoding=encoding)
            print(f"✅ 使用编码: {encoding}")
            break
        except Exception as e:
            print(f"⚠️ 编码 {encoding} 失败: {str(e)[:50]}")
    
    if df is None:
        print("❌ 无法读取CSV文件")
        return
    
    # 基本信息
    print("\n" + "-" * 60)
    print("数据形状:")
    print(f"  行数: {len(df):,}")
    print(f"  列数: {len(df.columns)}")
    
    print("\n" + "-" * 60)
    print("列名:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")
    
    print("\n" + "-" * 60)
    print("数据类型:")
    print(df.dtypes.to_string())
    
    print("\n" + "-" * 60)
    print("前5行数据:")
    print(df.head().to_string())
    
    print("\n" + "-" * 60)
    print("事件类型分布:")
    event_dist = df['event_type'].value_counts()
    for event_type, count in event_dist.items():
        pct = count / len(df) * 100
        print(f"  {event_type}: {count:,} ({pct:.2f}%)")
    
    print("\n" + "-" * 60)
    print("价格统计:")
    print(df['price'].describe())
    
    print("\n" + "-" * 60)
    print("缺失值统计:")
    missing = df.isnull().sum()
    for col, count in missing.items():
        if count > 0:
            pct = count / len(df) * 100
            print(f"  {col}: {count:,} ({pct:.2f}%)")
    
    print("\n" + "-" * 60)
    print("唯一值统计:")
    print(f"  用户数(user_id): {df['user_id'].nunique():,}")
    print(f"  会话数(user_session): {df['user_session'].nunique():,}")
    print(f"  产品数(product_id): {df['product_id'].nunique():,}")
    
    # 时间范围
    df['event_time'] = pd.to_datetime(df['event_time'])
    print("\n" + "-" * 60)
    print("时间范围:")
    print(f"  最早: {df['event_time'].min()}")
    print(f"  最晚: {df['event_time'].max()}")
    
    # 热门品类TOP10
    if 'category_code' in df.columns:
        print("\n" + "-" * 60)
        print("热门品类TOP10:")
        top_categories = df['category_code'].value_counts().head(10)
        for cat, count in top_categories.items():
            print(f"  {cat}: {count:,}")
    
    # 热门品牌TOP10
    if 'brand' in df.columns:
        print("\n" + "-" * 60)
        print("热门品牌TOP10:")
        top_brands = df['brand'].value_counts().head(10)
        for brand, count in top_brands.items():
            print(f"  {brand}: {count:,}")
    
    print("\n" + "=" * 60)
    print("✅ 数据预览完成!")
    print("=" * 60)

def main():
    csv_path = 'data/raw/2019-Oct.csv'
    
    if os.path.exists(csv_path):
        preview_data(csv_path, nrows=100000)
    else:
        print(f"❌ 文件不存在: {csv_path}")
        print("\n请先下载数据集,参考: docs/dataset_download_guide.md")
        print("\n当前 data/raw/ 目录内容:")
        raw_dir = 'data/raw/'
        if os.path.exists(raw_dir):
            files = os.listdir(raw_dir)
            if files:
                for f in files:
                    print(f"  - {f}")
            else:
                print("  (空目录)")
        else:
            print("  data/raw/ 目录不存在")

if __name__ == '__main__':
    main()
