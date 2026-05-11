# 电商用户行为数据分析项目

## 项目简介
基于Kaggle电商行为数据集(E-commerce Behavior Data from Multi-Category Store),进行全方位的用户行为分析,包括:
- 描述性分析:了解用户行为现状
- 诊断性分析:找出转化瓶颈与流失原因
- 预测性分析:构建用户购买预测模型

## 技术栈
- **Python**: 数据处理、分析、建模
- **MySQL**: 数据存储与查询
- **PowerBI**: 数据可视化看板

## 项目结构
```
data_analysis_01/
├── data/
│   ├── raw/              # 原始数据(Kaggle下载)
│   ├── processed/        # 清洗后数据
│   └── external/         # 外部参考数据
├── scripts/
│   ├── 01_import_data.py       # 数据导入MySQL
│   ├── 02_data_cleaning.py     # 数据清洗
│   ├── 03_eda_analysis.py      # 探索性分析
│   ├── 04_ml_models.py         # 机器学习建模
│   └── utils.py                # 工具函数
├── notebooks/
│   ├── 01_EDA.ipynb            # 探索性分析笔记本
│   ├── 02_Modeling.ipynb       # 建模笔记本
│   └── 03_Business_Report.ipynb # 业务报告
├── powerbi/
│   └── ecommerce_dashboard.pbix  # PowerBI看板
├── docs/
│   ├── project_plan.md           # 项目计划
│   ├── data_dictionary.md        # 数据字典
│   ├── analysis_report.md        # 分析报告
│   └── setup_guide.md            # 环境配置指南
├── requirements.txt              # Python依赖
└── README.md                     # 项目说明
```

## 快速开始

### 1. 环境配置
```bash
# 创建虚拟环境
python -m venv venv

# 激活环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 数据集下载
详见: [docs/setup_guide.md](docs/setup_guide.md)

### 3. MySQL配置
```bash
# 创建数据库
mysql -u root -p
CREATE DATABASE ecommerce_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 运行脚本
```bash
# 导入数据
python scripts/01_import_data.py

# 数据清洗
python scripts/02_data_cleaning.py

# 探索性分析
jupyter notebook notebooks/01_EDA.ipynb
```

## 数据集说明
- **来源**: Kaggle - E-commerce Behavior Data from Multi-Category Store
- **提供方**: REES46 Technologies
- **链接**: https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store
- **数据量**: 约1亿+事件记录(可按月份下载)
- **字段**: event_time, event_type, product_id, category_id, category_code, brand, price, user_id, user_session

## 项目里程碑
| 阶段 | 内容 | 预计完成 |
|------|------|----------|
| 阶段1 | 项目目标定义与数据集选择 | Week 1 |
| 阶段2 | 数据源梳理与MySQL导入 | Week 1 |
| 阶段3 | 数据清洗与预处理 | Week 2 |
| 阶段4 | 探索性数据分析(EDA) | Week 2-3 |
| 阶段5 | 高阶分析与建模 | Week 4 |
| 阶段6 | PowerBI可视化看板 | Week 5 |
| 阶段7 | 项目文档整理 | Week 6 |

## 联系方式
- 项目协作方式: 问答驱动式协作
- 每个阶段完成后进行成果核验
