# BookCycle - 校园二手书交易平台

基于 FastAPI 构建的校园二手书交易平台后端 API 服务。

## 项目结构

```
BookCycle/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── database.py           # 数据库连接配置
│   ├── models.py             # SQLAlchemy 模型
│   ├── deps.py               # 依赖注入
│   ├── core/
│   │   ├── config.py         # 配置管理 (Pydantic Settings)
│   │   ├── security.py       # 安全相关（JWT、密码哈希）
│   │   └── exceptions.py     # 全局异常处理器
│   ├── schemas/
│   │   ├── common.py         # 通用响应模型
│   │   └── user.py           # 用户相关 Pydantic 模型
│   └── api/
│       └── v1/
│           ├── router.py     # API 路由汇总
│           └── endpoints/    # 各功能模块接口
│               ├── auth.py
│               ├── books.py
│               ├── categories.py
│               ├── tags.py
│               ├── search.py
│               ├── admin.py
│               └── favorites.py
├── .env                      # 环境变量配置
├── .gitignore
├── requirements.txt
└── README.md
```

## 环境要求

- Python 3.10+
- MySQL 8.0+

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd BookCycle
```

### 2. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env` 文件并根据实际情况修改数据库连接信息：

```env
DATABASE_URL=mysql+pymysql://root:rootroot@localhost:3306/bookcycle
SECRET_KEY=your-secret-key-change-in-production
```

### 5. 创建数据库

在 MySQL 中创建数据库：

```sql
CREATE DATABASE bookcycle CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. 运行项目

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. 访问 API 文档

启动后可通过以下地址访问交互式 API 文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 健康检查

```bash
curl http://localhost:8000/health
```

预期响应：

```json
{
  "code": 200,
  "message": "ok",
  "data": null
}
```
