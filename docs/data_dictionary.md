# 数据字典 - 电商用户行为数据集

## 数据集基本信息

| 属性 | 值 |
|------|-----|
| **数据集名称** | E-commerce Behavior Data from Multi-Category Store |
| **来源** | Kaggle |
| **提供方** | REES46 Technologies |
| **Kaggle链接** | https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store |
| **数据格式** | CSV |
| **文件大小** | 约2-3GB/月(压缩后约500MB) |
| **记录数** | 约2000万-3000万条/月 |
| **时间跨度** | 2019年7月 - 2020年4月(可选多个月份) |

---

## 字段详细说明

### 数据表: ecommerce_events

| 字段名 | 数据类型 | 说明 | 示例值 | 是否必填 |
|--------|----------|------|--------|----------|
| **event_time** | DATETIME | 事件发生时间(UTC时区) | 2019-11-01 08:30:45 | 是 |
| **event_type** | VARCHAR(20) | 事件类型 | view, cart, purchase, remove | 是 |
| **product_id** | BIGINT | 产品唯一ID | 1001234567 | 是 |
| **category_id** | BIGINT | 产品类别ID | 20589875 | 是 |
| **category_code** | VARCHAR(255) | 产品类别层级路径 | electronics.smartphone | 否 |
| **brand** | VARCHAR(100) | 品牌名称 | samsung, apple, xiaomi | 否 |
| **price** | DECIMAL(10,2) | 产品价格(美元) | 299.99 | 是 |
| **user_id** | BIGINT | 用户唯一ID | 512345678 | 是 |
| **user_session** | VARCHAR(64) | 用户会话ID(UUID) | 5fa27a54-7c3d-4e21-... | 是 |

---

## 字段枚举值说明

### event_type (事件类型)

| 值 | 含义 | 说明 | 业务意义 |
|-----|------|------|----------|
| **view** | 浏览 | 用户查看了商品详情页 | 用户兴趣指标 |
| **cart** | 加购 | 用户将商品加入购物车 | 购买意向指标 |
| **purchase** | 购买 | 用户完成购买 | 转化指标 |
| **remove** | 移除 | 用户从购物车移除商品 | 流失信号 |

### category_code (类别代码)

采用层级结构,格式为: `大类.中类.小类`

常见类别示例:
- `electronics.smartphone` - 智能手机
- `electronics.notebook` - 笔记本电脑
- `apparel.shoes` - 鞋类
- `furniture.chair` - 椅子
- `computers.desktop` - 台式电脑

---

## 数据关系说明

### 主键与唯一性
- **无单一主键**: 数据表为事件日志格式
- **用户唯一标识**: user_id
- **会话标识**: user_session (同一用户不同会话ID不同)
- **产品唯一标识**: product_id

### 数据关联
```
用户(user_id)
  ├── 多个会话(user_session)
  │     └── 多个事件(event_type)
  │           └── 多个产品(product_id)
  │
  └── 跨会话行为追踪
```

---

## 数据特征

### 时间特征
- **时区**: UTC
- **时间粒度**: 精确到秒
- **覆盖范围**: 连续月份(可选择1-3个月分析)

### 数值范围参考

| 字段 | 最小值 | 最大值 | 典型值 |
|------|--------|--------|--------|
| price | 0.01 | 10000+ | 20-200 |
| product_id | 1000000000+ | 5000000000+ | - |
| user_id | 500000000+ | 570000000+ | - |

### 缺失值情况
- **category_code**: 约10-20%缺失(部分商品无类别标签)
- **brand**: 约20-30%缺失(部分商品无品牌信息)
- 其他字段: 基本完整

---

## MySQL表结构设计

### 主表: events

```sql
CREATE TABLE events (
    event_time DATETIME NOT NULL COMMENT '事件发生时间',
    event_type VARCHAR(20) NOT NULL COMMENT '事件类型: view/cart/purchase/remove',
    product_id BIGINT NOT NULL COMMENT '产品ID',
    category_id BIGINT COMMENT '类别ID',
    category_code VARCHAR(255) COMMENT '类别层级路径',
    brand VARCHAR(100) COMMENT '品牌名称',
    price DECIMAL(10,2) NOT NULL COMMENT '价格(美元)',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    user_session VARCHAR(64) NOT NULL COMMENT '会话ID',
    
    INDEX idx_user_id (user_id),
    INDEX idx_product_id (product_id),
    INDEX idx_event_time (event_time),
    INDEX idx_event_type (event_type),
    INDEX idx_user_session (user_session)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='电商用户行为事件表';
```

### 索引设计说明
- **idx_user_id**: 支持用户维度查询(留存、行为分析)
- **idx_product_id**: 支持商品维度查询(热销、品类分析)
- **idx_event_time**: 支持时间序列查询(趋势、留存)
- **idx_event_type**: 支持转化漏斗查询
- **idx_user_session**: 支持会话分析

---

## 数据质量注意事项

### 1. 数据一致性
- 同一user_session内的事件按时间顺序排列
- user_id永久不变,跨会话可追踪

### 2. 异常值处理
- **价格异常**: 0元商品、极高价格商品需识别
- **时间异常**: 未来时间、时间倒序需清洗

### 3. 数据偏差
- **品类偏差**: 不同品类用户行为模式不同
- **时间偏差**: 促销期间行为与日常不同

---

## 分析维度设计

### 用户维度
- 用户ID (user_id)
- 活跃度(事件频次)
- 购买力(平均订单金额)
- 忠诚度(购买频次)

### 时间维度
- 日期
- 小时
- 星期
- 月份

### 商品维度
- 商品ID (product_id)
- 品类 (category_code)
- 品牌 (brand)
- 价格区间

### 行为维度
- 事件类型 (event_type)
- 会话ID (user_session)
- 行为路径

---

## 衍生指标定义

| 指标名称 | 计算公式 | 说明 |
|----------|----------|------|
| 转化率(浏览→购买) | purchase数 / view数 | 核心转化指标 |
| 加购率 | cart数 / view数 | 购买意向指标 |
| 客单价 | 购买总金额 / 购买用户数 | 消费能力指标 |
| 会话长度 | 同一session的事件数 | 用户参与度 |
| 复购率 | 购买2次+用户数 / 总购买用户数 | 用户忠诚度 |
| 浏览深度 | 用户view的产品数 | 探索意愿 |
| 跳出率 | 仅1个事件的session占比 | 页面吸引力 |

---

## 下一步
数据字典确认后,将指导您下载数据并导入MySQL。
