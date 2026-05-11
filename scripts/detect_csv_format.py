"""
探测CSV文件编码和格式
"""

import chardet

def detect_csv_format(file_path):
    print("=" * 60)
    print("CSV文件探测")
    print("=" * 60)
    
    # 检测编码
    with open(file_path, 'rb') as f:
        raw_data = f.read(100000)
        result = chardet.detect(raw_data)
        print(f"\n📋 检测到的编码: {result['encoding']} (置信度: {result['confidence']:.2%})")
    
    # 读取前10行查看格式
    print("\n📄 前10行内容:")
    print("-" * 60)
    encodings_to_try = ['utf-8', 'latin-1', 'iso-8859-1', 'gbk', 'gb2312']
    
    for enc in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                for i in range(10):
                    line = f.readline()
                    print(f"行{i+1}: {line[:150]}...")
            print(f"\n✅ 编码 {enc} 可以成功读取!")
            break
        except Exception as e:
            print(f"❌ 编码 {enc} 失败: {e}")

if __name__ == '__main__':
    detect_csv_format('data/raw/2019-Oct.csv')
