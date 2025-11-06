# IT岗位记录系统

这是一个用于记录和管理IT岗位信息的系统，主要用于训练数据库的增删改查操作。

## 功能特性

1. **岗位管理**
   - 添加岗位（企业名称、岗位名称、薪资、具体要求、多标签）
   - 查看岗位列表
   - 多条件筛选查询岗位
   - 编辑岗位信息
   - 删除岗位

2. **标签管理**
   - 预定义常用IT技能标签
   - 为岗位分配多个标签

3. **数据可视化**
   - 使用ECharts对标签进行统计分析
   - 词云图展示岗位技术要求

4. **课程推荐**
   - 基于岗位标签推荐相关课程
   - 超链接形式展示推荐课程

## 技术栈

- **后端**: Python + Flask
- **前端**: HTML + Vue.js + Element UI
- **数据库**: MySQL
- **图表库**: ECharts

## 安装和运行

### 1. 环境准备

确保已安装：
- Python 3.7+
- MySQL数据库

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 数据库配置

在 `app.py` 中修改数据库配置信息：

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'db4',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}
```

### 4. 创建数据库

在MySQL中创建数据库：

```sql
CREATE DATABASE db4 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. 运行应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 上运行。

### 6. 访问前端页面

打开浏览器访问 `http://localhost:5000/index.html` 即可使用系统功能。

## API接口文档

### 标签相关
- `GET /api/tags` - 获取所有预定义标签

### 岗位相关
- `POST /api/jobs` - 添加岗位
- `GET /api/jobs` - 获取岗位列表（支持多条件查询）
- `GET /api/jobs/<id>` - 获取岗位详情
- `PUT /api/jobs/<id>` - 更新岗位信息
- `DELETE /api/jobs/<id>` - 删除岗位

### 统计相关
- `GET /api/tags/stats` - 获取标签统计数据
- `GET /api/recommendations` - 获取推荐课程

## 项目结构

```
.
├── app.py              # Flask后端应用
├── index.html          # 前端页面
├── requirements.txt    # 项目依赖
└── README.md           # 项目说明文档
```

## 开发说明

1. 后端使用Flask框架提供RESTful API接口
2. 前端使用Vue.js和Element UI构建用户界面
3. 数据库使用MySQL存储岗位和标签信息
4. 使用ECharts实现数据可视化功能
5. 支持跨域请求（CORS）

## 注意事项

1. 首次运行时会自动创建数据库表结构
2. 预定义的标签可以在 `app.py` 中的 `PREDEFINED_TAGS` 列表中修改
3. 推荐课程信息可以在 `app.py` 中的 `COURSE_RECOMMENDATIONS` 字典中修改