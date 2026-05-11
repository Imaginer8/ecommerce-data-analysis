# 数据集下载指引

## 一、数据集概览

| 属性 | 详情 |
|------|------|
| **名称** | E-commerce Behavior Data from Multi-Category Store |
| **Kaggle链接** | https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store |
| **提供方** | REES46 Technologies |
| **许可证** | 开放数据,可用于学习研究 |

## 二、可下载的数据文件

数据集按月份组织,每月一个CSV文件:

| 文件名 | 时间范围 | 记录数 | 文件大小(压缩) |
|--------|----------|--------|----------------|
| 2019-Oct.csv.gz | 2019年10月 | ~4300万 | ~550MB |
| 2019-Nov.csv.gz | 2019年11月 | ~2700万 | ~350MB |
| 2019-Dec.csv.gz | 2019年12月 | ~4100万 | ~520MB |
| 2020-Jan.csv.gz | 2020年1月 | ~1500万 | ~200MB |
| 2020-Feb.csv.gz | 2020年2月 | ~1500万 | ~200MB |
| 2020-Mar.csv.gz | 2020年3月 | ~1400万 | ~180MB |
| 2020-Apr.csv.gz | 2020年4月 | ~1200万 | ~160MB |

**建议**: 
- 初学者: 先下载 **2020-Jan.csv.gz** (1500万条,200MB),数据量适中
- 进阶分析: 下载 **2019-Nov.csv.gz** (含双十一,促销行为丰富)
- 不建议一次性下载所有月份

## 三、下载方式

### 方式一: 使用Kaggle API(推荐)

#### 3.1 配置Kaggle API
确保已完成[setup_guide.md](setup_guide.md)中的Kaggle API配置。

#### 3.2 执行下载
```bash
# 进入项目数据目录
cd d:\workspace\trae\data_analysis\data_analysis_01\data\raw

# 下载2020年1月数据(推荐)
kaggle datasets download -d mkechinov/ecommerce-behavior-data-from-multi-category-store -f 2020-Jan.csv.gz

# 如需下载其他月份,替换文件名
# kaggle datasets download -d mkechinov/ecommerce-behavior-data-from-multi-category-store -f 2019-Nov.csv.gz
```

#### 3.3 解压文件
```bash
# Windows PowerShell
Expand-Archive -Path 2020-Jan.csv.gz -DestinationPath .

# 或使用7-Zip(需安装)
7z x 2020-Jan.csv.gz

# 或使用Python
python -c "
import gzip
import shutil
with gzip.open('2020-Jan.csv.gz', 'rb') as f_in:
    with open('2020-Jan.csv', 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)
print('解压完成!')
"
```

### 方式二: Kaggle网页下载

#### 3.4 网页操作步骤
1. 访问数据集页面: https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store
2. 点击"Download"按钮
3. 选择需要的月份文件
4. 下载到本地后,移动到 `data/raw/` 目录
5. 解压.gz文件(使用7-Zip或Bandizip)

---

## 四、数据验证

### 4.1 检查文件完整性
下载完成后,验证文件:
```bash
# Windows PowerShell
# 查看文件大小
Get-Item 2020-Jan.csv | Select-Object Name, Length

# 查看前10行
Get-Content 2020-Jan.csv -TotalCount 10
```

### 4.2 使用Python快速预览
创建文件 `preview_data.py`:
```python
import pandas as pd

# 读取前100万行(快速预览)
df = pd.read_csv('data/raw/2020-Jan.csv', nrows=1000000)

print("=" * 60)
print("数据概览")
print("=" * 60)
print(f"\n数据形状: {df.shape}")
print(f"\n列名: {df.columns.tolist()}")
print(f"\n数据类型:\n{df.dtypes}")
print(f"\n前5行:\n{df.head()}")
print(f"\n事件类型分布:\n{df['event_type'].value_counts()}")
print(f"\n基本统计:\n{df.describe()}")
print(f"\n缺失值统计:\n{df.isnull().sum()}")
```

运行:
```bash
python preview_data.py
```

---

## 五、存储规划

### 5.1 目录结构
```
data/
├── raw/              # 存放原始下载文件
│   ├── 2020-Jan.csv.gz      # 压缩包
│   └── 2020-Jan.csv         # 解压后的CSV
├── processed/        # 存放清洗后数据(后续阶段使用)
│   └── cleaned_2020-Jan.csv
└── external/         # 外部参考数据(如品类映射表)
```

### 5.2 磁盘空间预估
| 文件 | 空间 |
|------|------|
| 原始CSV.gz | 200MB |
| 解压后CSV | 1.5-2GB |
| MySQL数据库 | 3-5GB |
| 总计 | 约5GB |

---

## 六、常见问题

### Q1: Kaggle API下载失败
**错误**: `401 Unauthorized`
**解决**: 检查kaggle.json配置,重新生成Token

### Q2: 下载速度慢
**解决**: 
- Kaggle服务器在海外,可能需要较长时间
- 建议使用稳定的网络连接
- 可考虑使用网页下载+迅雷等工具加速

### Q3: CSV文件太大无法用Excel打开
**说明**: 这是正常的,Excel最大支持约100万行
**解决**: 
- 使用Python pandas读取
- 或使用数据库导入后查询

### Q4: 解压后文件损坏
**解决**: 
- 重新下载文件
- 检查下载文件大小是否与网页一致

---

## 七、下载检查清单

完成以下所有项后,回复我进行下一阶段:

- [ ] Kaggle API已配置完成
- [ ] 数据文件已下载到 `data/raw/` 目录
- [ ] .gz文件已解压为.csv
- [ ] 使用Python脚本成功预览数据
- [ ] 确认数据格式与数据字典一致

---

## 下一步
数据下载完成后,我将指导您:
1. 设计MySQL表结构
2. 编写数据导入脚本
3. 将数据高效导入MySQL

请完成下载后回复我!
