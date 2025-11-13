from flask import Flask, render_template, jsonify
import sqlite3
import os
import time
from datetime import datetime

app = Flask(__name__)

# 数据库文件路径
DATABASE = 'merged_data.db'

def get_db_connection():
    """创建数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # 允许按列名访问
    return conn

def get_table_data():
    """获取主表和汇总表的数据"""
    conn = get_db_connection()
    
    try:
        # 获取主表数据
        main_data = conn.execute('SELECT * FROM main_table').fetchall()
        
        # 获取汇总表数据
        summary_data = conn.execute('SELECT * FROM summary_table').fetchall()
        
        # 获取数据库最后修改时间
        db_stat = os.stat(DATABASE)
        last_modified = datetime.fromtimestamp(db_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        
        return {
            'main_table': [dict(row) for row in main_data],
            'summary_table': [dict(row) for row in summary_data],
            'last_modified': last_modified,
            'total_records': len(main_data)
        }
    finally:
        conn.close()

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    """API端点：获取数据"""
    data = get_table_data()
    return jsonify(data)

@app.route('/api/refresh')
def refresh_data():
    """API端点：刷新数据"""
    data = get_table_data()
    return jsonify({
        'success': True,
        'last_modified': data['last_modified'],
        'total_records': data['total_records']
    })

@app.route('/api/status')
def get_status():
    """API端点：检查数据库状态"""
    if not os.path.exists(DATABASE):
        return jsonify({'exists': False, 'message': '数据库文件不存在'})
    
    try:
        data = get_table_data()
        return jsonify({
            'exists': True,
            'last_modified': data['last_modified'],
            'total_records': data['total_records']
        })
    except Exception as e:
        return jsonify({'exists': False, 'message': str(e)})

if __name__ == '__main__':
    # 检查数据库是否存在
    if not os.path.exists(DATABASE):
        print("⚠️  警告：数据库文件不存在，请先运行 clean_and_merge.py")
        print("正在尝试创建数据库...")
        try:
            from clean_and_merge import clean_and_merge
            clean_and_merge()
        except Exception as e:
            print(f"❌ 创建数据库失败: {e}")
            print("请手动运行: python clean_and_merge.py")
    
    print("🚀 Flask应用启动中...")
    print("📊 访问地址: http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)