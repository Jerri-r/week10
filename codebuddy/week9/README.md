# Step2 - 容器化Web应用

这是一个使用Docker容器化的Web应用演示，包含Web服务和数据库。

## 项目结构

```
week9/
├── app.py                 # Flask应用主文件
├── requirements.txt       # Python依赖
├── Dockerfile            # Web服务容器配置
├── docker-compose.yml    # 多容器编排配置
├── docker-start.bat      # Windows启动脚本
├── start.bat             # 本地启动脚本
└── Step2-data/           # 数据持久化目录
```

## 容器架构

- **Web服务容器**: Flask应用，端口映射 3000:8000
- **数据库容器**: PostgreSQL数据库，端口映射 5432:5432
- **数据持久化**: 所有数据存储在Step2-data文件夹中

## 启动方法

### 方法1：使用Docker Compose（推荐）
```bash
# 构建并启动所有容器
docker-compose up --build

# 后台运行
docker-compose up -d

# 停止容器
docker-compose down
```

### 方法2：使用Windows启动脚本
双击 `docker-start.bat` 文件

## 访问应用

- Web应用: http://localhost:3000
- 数据库: localhost:5432 (用户名: user, 密码: password)

## 功能特性

1. ✅ 包含数据库（PostgreSQL）
2. ✅ 动态数据展示（用户信息表）
3. ✅ 多容器架构（Web服务 + 数据库）
4. ✅ 端口映射（3000:8000）
5. ✅ 数据持久化（Step2-data文件夹）

## 数据持久化

所有数据库数据都存储在 `Step2-data` 文件夹中：
- 数据库文件保存在容器外部
- 即使容器重启，数据也不会丢失
- 支持数据备份和迁移