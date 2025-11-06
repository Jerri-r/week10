from flask import Flask, render_template
import psycopg2
import os
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host='db',
        database='mydatabase',
        user='user',
        password='password',
        port=5432
    )
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 创建用户表
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 插入示例数据
    cur.execute('''
        INSERT INTO users (name, email) VALUES 
        ('张三', 'zhangsan@example.com'),
        ('李四', 'lisi@example.com'),
        ('王五', 'wangwu@example.com')
        ON CONFLICT (email) DO NOTHING
    ''')
    
    conn.commit()
    cur.close()
    conn.close()

@app.route('/')
def index():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # 获取所有用户
        cur.execute('SELECT * FROM users ORDER BY created_at DESC')
        users = cur.fetchall()
        
        cur.close()
        conn.close()
        
        # 生成HTML页面
        html_content = f"""
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Step2 - 容器化Web应用</title>
            <style>
                body {{
                    font-family: 'Microsoft YaHei', Arial, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .container {{
                    max-width: 1000px;
                    margin: 0 auto;
                    background: white;
                    padding: 40px;
                    border-radius: 15px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                }}
                h1 {{
                    color: #333;
                    text-align: center;
                    margin-bottom: 30px;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 10px;
                }}
                .info-box {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 30px;
                    border-left: 4px solid #667eea;
                }}
                .user-table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}
                .user-table th, .user-table td {{
                    border: 1px solid #ddd;
                    padding: 12px;
                    text-align: left;
                }}
                .user-table th {{
                    background-color: #667eea;
                    color: white;
                }}
                .user-table tr:nth-child(even) {{
                    background-color: #f2f2f2;
                }}
                .status {{
                    color: #28a745;
                    font-weight: bold;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Step2 - 容器化Web应用</h1>
                
                <div class="info-box">
                    <h2>应用信息</h2>
                    <p><strong>状态：</strong><span class="status">✓ 运行正常</span></p>
                    <p><strong>数据库连接：</strong><span class="status">✓ 已连接</span></p>
                    <p><strong>容器数量：</strong>2个（Web服务 + 数据库）</p>
                    <p><strong>端口映射：</strong>3000:8000</p>
                    <p><strong>数据持久化：</strong>Step2-data文件夹</p>
                </div>
                
                <h2>用户数据</h2>
                <table class="user-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>姓名</th>
                            <th>邮箱</th>
                            <th>创建时间</th>
                        </tr>
                    </thead>
                    <tbody>
        """
        
        for user in users:
            html_content += f"""
                        <tr>
                            <td>{user[0]}</td>
                            <td>{user[1]}</td>
                            <td>{user[2]}</td>
                            <td>{user[3].strftime('%Y-%m-%d %H:%M:%S')}</td>
                        </tr>
            """
        
        html_content += """
                    </tbody>
                </table>
                
                <div style="margin-top: 30px; text-align: center; color: #666;">
                    <p>这是一个使用Docker容器化的Web应用演示</p>
                    <p>包含Web服务和PostgreSQL数据库两个容器</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content
        
    except Exception as e:
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>错误</title></head>
        <body>
            <h1>数据库连接错误</h1>
            <p>错误信息: {str(e)}</p>
        </body>
        </html>
        """

if __name__ == '__main__':
    # 等待数据库启动并初始化
    import time
    time.sleep(10)
    init_db()
    app.run(host='0.0.0.0', port=8000, debug=True)