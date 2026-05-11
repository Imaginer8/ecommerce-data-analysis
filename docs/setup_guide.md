# 环境配置指南

## 一、Python环境配置

### 1.1 检查Python版本

```bash
python --version
```

要求: Python 3.9 或更高版本

**如果未安装Python**:

- 访问: <https://www.python.org/downloads/>
- 下载并安装Python 3.10+
- 安装时勾选"Add Python to PATH"

### 1.2 创建虚拟环境

```bash
# 进入项目目录
cd d:\workspace\trae\data_analysis\data_analysis_01

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate

# 激活后命令行前缀应显示 (venv)
```

### 1.3 安装依赖包

```bash
# 使用清华镜像源加速下载
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用默认源
pip install -r requirements.txt
```

**安装验证**:

```bash
python -c "import pandas; import pymysql; print('环境配置成功!')"
```

### 1.4 安装Jupyter Notebook

```bash
pip install jupyter

# 启动
jupyter notebook
```

***

## 二、MySQL环境配置

### 2.1 检查MySQL状态

您已安装MySQL 8.0.12,检查是否运行:

```bash
# Windows服务检查
net start | findstr MySQL

# 或使用PowerShell
Get-Service -Name MySQL*
```

**如果MySQL未启动**:

```bash
# 启动MySQL服务
net start MySQL80
# 或根据您的服务名
net start MySQL
```

### 2.2 MySQL连接测试

```bash
mysql -u root -p
# 输入密码后进入MySQL命令行
```

### 2.3 创建项目数据库

```sql
-- 登录MySQL后执行
CREATE DATABASE ecommerce_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 验证
SHOW DATABASES;

-- 创建专用用户(可选,更安全)
CREATE USER 'ecommerce_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON ecommerce_analysis.* TO 'ecommerce_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2.4 MySQL配置优化(千万级数据)

编辑MySQL配置文件(my.ini,位于MySQL安装目录):

```ini
[mysqld]
# 增加缓冲区大小
innodb_buffer_pool_size = 2G
max_allowed_packet = 64M

# 批量导入优化
innodb_flush_log_at_trx_commit = 2
sync_binlog = 0
```

修改后重启MySQL服务。

***

## 三、Kaggle API配置

### 3.1 安装Kaggle库

```bash
pip install kaggle
```

### 3.2 获取Kaggle API Token

1. 登录Kaggle: <https://www.kaggle.com/>
2. 点击右上角头像 → Settings
3. 滚动到"API"部分
4. 点击"Create New API Token"
5. 下载`kaggle.json`文件

### 3.3 配置Token

**Windows系统**:

```bash
# 创建kaggle配置目录
mkdir %USERPROFILE%\.kaggle

# 将下载的kaggle.json复制到该目录
# 路径: C:\Users\你的用户名\.kaggle\kaggle.json
```

**验证配置**:

```bash
kaggle datasets list
# 如果能列出数据集,说明配置成功
```

***

## 四、PowerBI安装

### 4.1 下载

- 访问: <https://powerbi.microsoft.com/desktop/>
- 下载PowerBI Desktop(免费)

### 4.2 安装

- 运行安装程序,使用默认设置即可
- 建议使用Windows 10/11系统

### 4.3 首次启动

- 打开PowerBI Desktop
- 无需登录即可使用基本功能
- 建议登录Microsoft账号以解锁完整功能

***

## 五、环境验证

### 5.1 运行验证脚本

创建文件 `verify_setup.py`:

```python
import sys

def check_package(package_name, import_name=None):
    try:
        if import_name:
            __import__(import_name)
        else:
            __import__(package_name)
        print(f"✅ {package_name} 已安装")
        return True
    except ImportError:
        print(f"❌ {package_name} 未安装")
        return False

print("=" * 50)
print("环境验证检查")
print("=" * 50)

packages = [
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("matplotlib", "matplotlib.pyplot"),
    ("seaborn", "seaborn"),
    ("plotly", "plotly"),
    ("scikit-learn", "sklearn"),
    ("pymysql", "pymysql"),
    ("sqlalchemy", "sqlalchemy"),
]

all_ok = True
for pkg_name, import_name in packages:
    if not check_package(pkg_name, import_name):
        all_ok = False

print("\n" + "=" * 50)
if all_ok:
    print("✅ 所有Python依赖包已正确安装!")
else:
    print("⚠️ 部分包未安装,请运行: pip install -r requirements.txt")

# 检查MySQL连接
try:
    import pymysql
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='your_password',  # 修改为您的密码
        database='ecommerce_analysis'
    )
    print("✅ MySQL连接成功!")
    conn.close()
except Exception as e:
    print(f"⚠️ MySQL连接失败: {e}")
    print("请检查: 1.MySQL是否启动 2.密码是否正确 3.数据库是否创建")

print("=" * 50)
```

**运行验证**:

```bash
python verify_setup.py
```

***

## 六、常见问题

### Q1: pip安装速度慢

**解决方案**: 使用国内镜像源

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: MySQL连接失败

**检查清单**:

1. MySQL服务是否启动: `net start | findstr MySQL`
2. 用户名密码是否正确
3. 数据库是否已创建
4. 防火墙是否阻止3306端口

### Q3: Kaggle API认证失败

**解决方案**:

1. 确认kaggle.json路径正确: `%USERPROFILE%\.kaggle\kaggle.json`
2. 检查文件权限(应仅当前用户可读)
3. 重新生成API Token

### Q4: 内存不足

千万级数据需要较大内存:

- 建议: 8GB RAM起步
- 优化: 使用分块读取(chunksize)
- 备选: 只下载单月数据(约2000万条)

***

## 七、环境配置检查清单

完成以下所有项后,第一阶段环境配置即完成:

- [ ] Python 3.9+ 已安装
- [ ] 虚拟环境已创建并激活
- [ ] 所有依赖包已安装(运行verify\_setup.py验证)
- [ ] MySQL 8.0+ 已安装并启动
- [ ] 项目数据库 ecommerce\_analysis 已创建
- [ ] Kaggle API Token已配置
- [ ] PowerBI Desktop已安装
- [ ] 验证脚本无报错

***

## 下一步

环境配置完成后,请回复我,我将指导您下载数据集并进行初步探索。
