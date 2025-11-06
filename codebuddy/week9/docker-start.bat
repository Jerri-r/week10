@echo off
echo ========================================
echo Step2 - 容器化Web应用启动脚本
echo ========================================
echo.

echo 1. 停止并删除现有容器...
docker-compose down

echo.
echo 2. 构建并启动容器...
docker-compose up --build

echo.
echo 应用启动完成！
echo 访问地址: http://localhost:3000
echo.
echo 按任意键退出...
pause >nul