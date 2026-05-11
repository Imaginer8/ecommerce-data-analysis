# 第一阶段任务执行清单

## 任务概览
本阶段目标: 完成环境配置、数据集下载、项目初始化

**预计耗时**: 2-3天

---

## 任务列表

### ✅ 已完成(由我提供)
- [x] 创建项目文件结构
- [x] 编写 requirements.txt (Python依赖清单)
- [x] 编写环境配置指南 (docs/setup_guide.md)
- [x] 编写数据字典 (docs/data_dictionary.md)
- [x] 编写数据集下载指引 (docs/dataset_download_guide.md)
- [x] 编写项目目标说明书 (docs/project_objectives.md)
- [x] 创建数据导入脚本 (scripts/01_import_data.py)
- [x] 创建数据预览脚本 (scripts/preview_data.py)
- [x] 创建工具函数模块 (scripts/utils.py)

---

### 🔧 需要您执行的任务

#### 任务1: 配置Python环境
**预计耗时**: 30分钟

**步骤**:
```bash
# 1. 进入项目目录
cd d:\workspace\trae\data_analysis\data_analysis_01

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
venv\Scripts\activate

# 4. 安装依赖包
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 5. 验证环境
python verify_setup.py
```

**验收标准**:
- [ ] verify_setup.py 运行无报错
- [ ] 所有Python依赖包显示✅已安装
- [ ] MySQL连接成功

**可能遇到的问题**:
- 如果pip安装慢: 使用清华镜像源(已在命令中)
- 如果MySQL连接失败: 检查MySQL服务是否启动,修改verify_setup.py中的密码

---

#### 任务2: 创建MySQL数据库
**预计耗时**: 10分钟

**步骤**:
```bash
# 1. 登录MySQL
mysql -u root -p
# 输入密码

# 2. 创建数据库
CREATE DATABASE ecommerce_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 3. 验证
SHOW DATABASES;

# 4. 退出
exit;
```

**验收标准**:
- [ ] 数据库 ecommerce_analysis 创建成功
- [ ] verify_setup.py 显示"✅ 数据库 ecommerce_analysis 已创建"

---

#### 任务3: 下载数据集
**预计耗时**: 1-2小时(取决于网速)

**方式一: 使用Kaggle API**
```bash
# 1. 确保已配置Kaggle API Token (参考 docs/setup_guide.md)

# 2. 进入数据目录
cd d:\workspace\trae\data_analysis\data_analysis_01\data\raw

# 3. 下载数据(推荐2020年1月)
kaggle datasets download -d mkechinov/ecommerce-behavior-data-from-multi-category-store -f 2020-Jan.csv.gz

# 4. 解压文件(Python方式)
python -c "
import gzip
import shutil
with gzip.open('2020-Jan.csv.gz', 'rb') as f_in:
    with open('2020-Jan.csv', 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)
print('解压完成!')
"
```

**方式二: Kaggle网页下载**
1. 访问: https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store
2. 点击"Download"下载完整数据集
3. 解压后找到 2020-Jan.csv 文件
4. 复制到 `data/raw/` 目录

**验收标准**:
- [ ] 文件 2020-Jan.csv 存在于 data/raw/ 目录
- [ ] 文件大小约 1.5-2GB

---

#### 任务4: 预览数据
**预计耗时**: 10分钟

**步骤**:
```bash
# 确保在虚拟环境中
cd d:\workspace\trae\data_analysis\data_analysis_01

# 运行预览脚本
python scripts/preview_data.py
```

**验收标准**:
- [ ] 脚本运行成功无报错
- [ ] 能看到数据形状、事件类型分布、缺失值统计等信息
- [ ] 数据格式与数据字典一致

---

#### 任务5: 导入数据到MySQL
**预计耗时**: 1-2小时(取决于机器性能)

**步骤**:
```bash
# 1. 修改数据库密码
# 编辑 scripts/01_import_data.py
# 将 DB_CONFIG 中的 'password' 改为您的MySQL密码

# 2. 同样修改 scripts/utils.py 中的密码

# 3. 运行导入脚本
python scripts/01_import_data.py
```

**验收标准**:
- [ ] 脚本运行完成无报错
- [ ] 显示数据总行数(约1500万)
- [ ] 验证信息显示正确的事件类型分布、时间范围等

---

## 完成确认

所有任务完成后,请回复我以下信息:

1. ✅ 环境验证是否通过? (verify_setup.py输出)
2. ✅ 数据集是否下载并解压成功? (文件大小)
3. ✅ 数据预览是否正常? (显示的主要信息)
4. ✅ MySQL导入是否完成? (总行数)

---

## 下一步

第一阶段完成后,我将指导您:
- 编写数据清洗脚本
- 处理缺失值和异常值
- 进行探索性数据分析(EDA)

**有任何问题随时提问!**
