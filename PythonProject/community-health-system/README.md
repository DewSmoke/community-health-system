# 社区健康检测管理信息系统

## 项目简介
社区健康检测管理信息系统是一个面向社区医疗机构的综合性健康管理平台，提供居民健康档案管理、日常健康检测录入、医生预约随访、健康数据统计分析、健康指标提醒、健康知识发布、线上坐诊咨询和药品常识查询等功能。

## 技术栈
- **后端**: Flask + SQLAlchemy + PyMySQL
- **前端**: Vue 3 + Element Plus + ECharts + Axios
- **数据库**: MySQL
- **构建工具**: Vite

## 项目结构
```
community-health-system/
├── backend/                    # 后端项目
│   ├── app.py                 # Flask应用入口
│   ├── config.py              # 配置文件
│   ├── requirements.txt       # Python依赖
│   ├── init_db.sql            # 数据库初始化脚本
│   ├── models/                # 数据模型
│   │   └── models.py
│   └── routes/                # API路由
│       ├── resident_routes.py
│       ├── health_check_routes.py
│       ├── medical_history_routes.py
│       ├── appointment_routes.py
│       ├── consultation_routes.py
│       ├── medicine_routes.py
│       ├── user_routes.py
│       ├── health_knowledge_routes.py
│       ├── statistics_routes.py
│       └── alert_routes.py
└── frontend/                  # 前端项目
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.js
        ├── App.vue
        ├── router.js
        ├── api/index.js
        └── views/
            ├── Dashboard.vue
            ├── Residents.vue
            ├── HealthChecks.vue
            ├── Appointments.vue
            ├── Statistics.vue
            ├── Alerts.vue
            ├── HealthKnowledge.vue
            ├── Consultations.vue
            └── Medicines.vue
```

## 功能模块

### 1. 居民健康档案管理 (jcm负责)
- 居民信息增删改查
- 病史记录管理
- 支持按姓名、身份证号、电话搜索

### 2. 日常健康检测录入 (jcm负责)
- 血压/血糖/体温/心率检测数据录入
- 设备结果录入
- 检测记录管理

### 3. 医生预约与随访记录 (cy负责)
- 预约登记
- 随访记录查询
- 预约状态管理（待处理/已完成/已取消）

### 4. 健康数据统计分析 (tjy负责)
- 按年龄分布统计
- 按指标统计平均值
- 异常人数统计
- 可视化图表展示

### 5. 健康指标状况提醒 (cy负责)
- 超出阈值自动标记
- 提醒列表展示
- 支持多种指标监控（血压、血糖、体温、心率）

### 6. 健康知识发布与查看 (lzk负责)
- 健康知识增删改查
- 分类管理
- 浏览量统计

### 7. 医生线上坐诊 (lzk负责)
- 居民在线提问
- 医生回复记录
- 咨询状态管理

### 8. 基础药品常识查询 (tjy负责)
- 药品信息录入
- 药品查询（名称、适应症）
- 药品详情查看

## 数据库设计

### 数据表清单
1. **residents** - 居民信息表
2. **health_check_records** - 健康检测记录表
3. **medical_histories** - 病史记录表
4. **doctor_appointments** - 医生预约表
5. **consultations** - 线上咨询记录表
6. **medicines** - 药品信息表
7. **users** - 用户表（管理员、医生、护士）
8. **health_knowledge** - 健康知识表

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 14+
- MySQL 5.7+

### 数据库配置

#### 方式一：使用Navicat初始化数据库（推荐）

1. 打开Navicat，连接到您的MySQL数据库服务器
2. 在连接上右键，选择"新建数据库"
3. 数据库名填写：`community_health`
4. 字符集选择：`utf8mb4`
5. 排序规则选择：`utf8mb4_unicode_ci`
6. 点击确定创建数据库

7. 双击打开新建的数据库，右键选择"运行SQL文件"
8. 选择项目中的 `backend/init_db.sql` 文件
9. 点击"开始"执行SQL脚本

或者：
1. 在Navicat中打开查询窗口（确保选中 community_health 数据库）
2. 打开 `backend/init_db.sql` 文件，复制全部内容
3. 粘贴到查询窗口中执行

#### 方式二：使用MySQL命令行（如果已安装MySQL客户端）

```bash
mysql -u 用户名 -p密码 -h 主机地址 < backend/init_db.sql
```

例如：
```bash
mysql -u root -p123456 -h 127.0.0.1 < backend/init_db.sql
```

#### 修改数据库连接配置

编辑 `backend/config.py` 文件，修改以下参数为您的实际数据库连接信息：

```python
MYSQL_HOST = '您的数据库主机地址'  # 例如 'localhost' 或 '127.0.0.1'
MYSQL_PORT = 3306  # 数据库端口
MYSQL_USER = '您的数据库用户名'  # 例如 'root'
MYSQL_PASSWORD = '您的数据库密码'  # 例如 '123456'
MYSQL_DATABASE = 'community_health'  # 数据库名称
```

### 后端启动

```bash
cd backend

# 创建虚拟环境（可选）
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py
```

后端服务默认运行在 `http://localhost:5000`

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务默认运行在 `http://localhost:3000`

## 默认账号

系统预置以下测试账号：

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| admin | admin123 | 管理员 | 系统管理员 |
| doctor1 | doctor123 | 医生 | 张医生（内科） |
| doctor2 | doctor123 | 医生 | 李医生（外科） |
| nurse1 | nurse123 | 护士 | 王护士 |

## 健康指标阈值设置

| 指标 | 正常范围 | 单位 |
|------|----------|------|
| 收缩压 | 90-140 | mmHg |
| 舒张压 | 60-90 | mmHg |
| 血糖 | 3.9-6.1 | mmol/L |
| 体温 | 36.0-37.3 | °C |
| 心率 | 60-100 | 次/分 |

## 团队成员与分工

| 成员 | 负责模块 | 其他职责 |
|------|----------|----------|
| cy | 医生预约与随访记录、健康指标状况提醒 | 系统部署与运维、系统监控与维护 |
| jcm | 居民健康档案管理、日常健康检测录入 | 数据库设计与维护、数据备份与恢复 |
| tjy | 健康数据统计分析、基础药品常识查询 | 系统架构与公共模块开发、模块的可视化功能开发 |
| lzk | 健康知识发布与查看、线上咨询记录管理 | 文档编写与维护，系统集成与测试 |

## API接口文档

### 居民管理 API
- `GET /api/residents/` - 获取居民列表
- `GET /api/residents/:id` - 获取居民详情
- `POST /api/residents/` - 添加居民
- `PUT /api/residents/:id` - 更新居民信息
- `DELETE /api/residents/:id` - 删除居民

### 健康检测 API
- `GET /api/health-checks/` - 获取检测记录列表
- `POST /api/health-checks/` - 录入检测结果
- `PUT /api/health-checks/:id` - 更新检测记录
- `DELETE /api/health-checks/:id` - 删除检测记录

### 预约管理 API
- `GET /api/appointments/` - 获取预约列表
- `POST /api/appointments/` - 创建预约
- `PUT /api/appointments/:id` - 更新预约
- `DELETE /api/appointments/:id` - 取消预约

### 统计分析 API
- `GET /api/statistics/age-distribution` - 年龄分布统计
- `GET /api/statistics/indicator-averages` - 指标平均值统计
- `GET /api/statistics/abnormal-count` - 异常指标统计
- `GET /api/statistics/overview` - 系统概览数据

### 健康提醒 API
- `GET /api/alerts/` - 获取异常指标提醒列表

### 健康知识 API
- `GET /api/health-knowledge/` - 获取健康知识列表
- `POST /api/health-knowledge/` - 发布健康知识
- `PUT /api/health-knowledge/:id` - 更新健康知识
- `DELETE /api/health-knowledge/:id` - 删除健康知识

### 在线咨询 API
- `GET /api/consultations/` - 获取咨询列表
- `POST /api/consultations/` - 提交咨询
- `PUT /api/consultations/:id/reply` - 回复咨询
- `DELETE /api/consultations/:id` - 删除咨询

### 药品管理 API
- `GET /api/medicines/` - 获取药品列表
- `POST /api/medicines/` - 添加药品
- `PUT /api/medicines/:id` - 更新药品信息
- `DELETE /api/medicines/:id` - 删除药品

## 注意事项

1. 首次运行前请先执行数据库初始化脚本
2. 确保MySQL服务正常运行
3. 数据库连接信息可在 `backend/config.py` 中修改
4. 前端代理配置在 `frontend/vite.config.js` 中设置
