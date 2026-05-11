"""
环境验证脚本
功能: 检查Python环境和MySQL连接是否正常
"""

import sys

def check_package(package_name, import_name=None):
    """检查包是否安装"""
    try:
        if import_name:
            __import__(import_name)
        else:
            __import__(package_name)
        print(f"✅ {package_name} 已安装")
        return True
    except ImportError as e:
        print(f"❌ {package_name} 未安装 - {e}")
        return False

def main():
    print("=" * 60)
    print("环境验证检查")
    print("=" * 60)
    print(f"Python版本: {sys.version}\n")
    
    # 检查Python依赖包
    packages = [
        ("pandas", "pandas"),
        ("numpy", "numpy"),
        ("matplotlib", "matplotlib.pyplot"),
        ("seaborn", "seaborn"),
        ("plotly", "plotly"),
        ("scikit-learn", "sklearn"),
        ("pymysql", "pymysql"),
        ("sqlalchemy", "sqlalchemy"),
        ("openpyxl", "openpyxl"),
    ]
    
    print("Python依赖包检查:")
    print("-" * 60)
    all_ok = True
    for pkg_name, import_name in packages:
        if not check_package(pkg_name, import_name):
            all_ok = False
    
    # 检查MySQL连接
    print("\n" + "-" * 60)
    print("MySQL连接检查:")
    print("-" * 60)
    try:
        import pymysql
        
        # 尝试连接MySQL
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='*****',  # 修改为您的MySQL密码
            database='ecommerce_analysis'
        )
        print("✅ MySQL连接成功!")
        
        # 检查数据库版本
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✅ MySQL版本: {version[0]}")
        
        # 检查数据库是否存在
        cursor.execute("SHOW DATABASES LIKE 'ecommerce_analysis'")
        result = cursor.fetchone()
        if result:
            print("✅ 数据库 ecommerce_analysis 已创建")
            
            # 检查表
            cursor.execute("SHOW TABLES FROM ecommerce_analysis")
            tables = cursor.fetchall()
            if tables:
                print(f"✅ 已创建 {len(tables)} 个表:")
                for table in tables:
                    print(f"   - {table[0]}")
            else:
                print("ℹ️ 数据库已创建,暂无表(正常,等待导入数据)")
        else:
            print("❌ 数据库 ecommerce_analysis 不存在")
            print("请执行: CREATE DATABASE ecommerce_analysis CHARACTER SET utf8mb4;")
        
        cursor.close()
        conn.close()
        
    except pymysql.err.OperationalError as e:
        print(f"❌ MySQL连接失败: {e}")
        print("请检查:")
        print("  1. MySQL服务是否启动 (net start MySQL)")
        print("  2. 用户名密码是否正确")
        print("  3. 数据库是否已创建")
    except Exception as e:
        print(f"⚠️ 检查过程出错: {e}")
    
    # 总结
    print("\n" + "=" * 60)
    if all_ok:
        print("✅ Python环境配置完成!")
    else:
        print("⚠️ 部分Python包未安装")
        print("请运行: pip install -r requirements.txt")
    print("=" * 60)

if __name__ == '__main__':
    main()
