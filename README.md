# Steam游戏数据可视化分析

基于Kaggle数据集和Steam平台API，对5075款Steam游戏数据进行清洗、处理和可视化分析。

## 项目概述

本项目旨在通过数据可视化的方式，帮助玩家了解Steam平台上的游戏分布情况，围绕价格、游戏类型、评分、人气等因素进行多维度分析，为游戏选择提供参考。

## 数据说明

- **数据来源**：Kaggle优质数据集 + Steam平台API
- **游戏数量**：5075款
- **分析维度**：
  - 游戏类型（7大类：动作、冒险、休闲、独立、角色扮演、模拟、其他）
  - 价格（人民币）
  - 评分（0-5分制）
  - 人气（在线高峰人数）
  - 发布年份（1993-2025）

## 项目结构

```
data_visualization/
├── data/                      # 数据文件目录
│   ├── games_raw.csv         # 原始数据
│   ├── games_cleaned.csv     # 清洗后数据
│   ├── basic_statistics.csv  # 基础统计数据
│   └── year_statistics.csv   # 年度统计数据
├── html/                     # HTML页面
│   ├── index.html            # 首页
│   ├── basic_analysis.html   # 基础分析页
│   ├── detail_analysis.html   # 详细分析页
│   ├── year_analysis.html    # 年度分析页
│   └── personal_pick.html   # 个人推荐页
├── css/                      # 样式文件
│   └── style.css             # 主样式表
├── js/                       # JavaScript文件
│   ├── echarts.js            # ECharts图表库
│   ├── script.js             # 首页脚本
│   ├── basic_analysis.js     # 基础分析脚本
│   ├── detail_analysis.js    # 详细分析脚本
│   └── year_analysis.js      # 年度分析脚本
├── img/                      # 图片资源
│   ├── 动作.png
│   ├── 冒险.png
│   ├── 休闲.png
│   ├── 独立.png
│   ├── 角色扮演.png
│   ├── 模拟.png
│   └── 其他.png
├── preprocess_games.py       # 数据预处理脚本
├── process_games.py          # 数据处理脚本
└── calculate_year_statistics.py  # 年度统计脚本
```

## 功能模块

### 1. 数据预处理

**preprocess_games.py** - 完整的数据预处理流程

- 缺失值处理：统计并处理缺失数据，剔除缺失率>20%的字段
- 异常值检测：使用IQR方法识别连续型变量的异常值
- 数据转换：
  - 评分文本转换为量化数值（0-5分制）
  - 游戏类型提取主类型并合并小众类型（占比<3%）
  - 发布日期标准化（YYYY-MM-DD格式）  

### 2. 数据处理

**process_games.py** - 从Steam平台抓取游戏数据

- 爬取Steam商店页面获取游戏价格和人气数据
- 支持断点续传功能
- 批量处理并定期保存结果
- 记录失败记录便于后续处理

### 3. 统计分析

**calculate_year_statistics.py** - 年度数据统计

- 按年份和游戏类型统计平均价格、平均人气、平均评分
- 生成年度统计数据供可视化使用

### 4. 可视化展示

#### 首页
- 动态星空背景效果
- 游戏类型卡片展示
- 项目介绍和说明

#### 基础分析页
- 各类型游戏平均价格对比
- 各类型游戏数量分布
- 各类型游戏平均评分对比
- 各类型游戏平均人气对比

#### 详细分析页
- 价格分布直方图
- 评分分布饼图
- 游戏类型与价格关系散点图
- 游戏类型与评分关系热力图

#### 年度分析页
- 各年度游戏发布数量趋势
- 各类型游戏年度价格变化
- 各类型游戏年度评分变化
- 各类型游戏年度人气变化

#### 个人推荐页
- 基于用户偏好的游戏推荐
- 交互式筛选功能

## 数据预处理规则

### 评分转换规则
| 原始评分 | 转换分数 |
|---------|---------|
| Overwhelmingly Positive | 5.0 |
| Very Positive | 4.0 |
| Positive | 3.0 |
| Mostly Positive | 2.5 |
| Mixed | 2.0 |
| Mostly Negative | 1.5 |
| Negative | 1.0 |
| Very Negative | 0.5 |
| Overwhelmingly Negative | 0.0 |

### 价格分段规则
| 价格范围（人民币） | 分段标签 |
|------------------|---------|
| ￥0 | 免费 |
| ￥0.01-50 | 低价 |
| ￥50.01-199 | 中价 |
| ￥＞199 | 高价 |

### 游戏类型分类
- 提取主类型：按逗号分隔取第一个类型
- 合并小众类型：占比<3%的类型合并为"其他"
- 主要类型：动作、冒险、休闲、独立、角色扮演、模拟、其他

## 技术栈

### 后端
- Python 3.x
- pandas - 数据处理
- numpy - 数值计算
- csv - CSV文件操作
- requests - HTTP请求
- BeautifulSoup4 - HTML解析

### 前端
- HTML5
- CSS3
- JavaScript (ES6+)
- ECharts - 数据可视化图表库

## 使用方法

### 环境要求
- Python 3.7+
- 现代浏览器（Chrome、Firefox、Edge等）

### 安装依赖
```bash
pip install pandas numpy requests beautifulsoup4
```

### 运行数据处理
```bash
# 数据预处理
python preprocess_games.py

# 数据抓取
python process_games.py

# 年度统计
python calculate_year_statistics.py
```

### 查看可视化
直接在浏览器中打开 `html/index.html` 文件即可开始浏览。

## 数据统计结果

### 缺失值处理
- 总记录数：5075条
- Released字段缺失率：0.47%
- 其他字段缺失率：0%

### 异常值处理
- price字段异常值：291条
- peak_players字段异常值：764条

### 最终数据质量
- 总字段数：14个
- 有效记录数：5075条
- 数据完整性：99.53%

## 注意事项

1. 本项目数据仅基于Kaggle数据集，未包含Steam平台所有游戏
2. 游戏类型以每款游戏的主要类型为准
3. 人气通过在线高峰人数反映
4. 评分根据Steam平台评分机制映射为0-5分制
5. 数据抓取功能需遵守Steam平台的使用条款和robots.txt规则


