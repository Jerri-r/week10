import pandas as pd
import sqlite3

# 汇率转换系数
CONVERSION_RATES = {
    'USD': 6.9,
    'EUR': 7.5,
    'CNY': 1.0,
    'JPY': 0.05
}

def clean_and_merge():
    """
    主要函数：读取数据文件，清洗数据，合并数据，并存储到SQLite数据库
    """
    # 1. 读取数据文件
    try:
        customer_df = pd.read_csv('data/customer.txt')
        order_df = pd.read_csv('data/order.txt')
        print("✓ 数据文件读取成功")
    except FileNotFoundError as e:
        print(f"❌ 文件未找到: {e}")
        return
    except Exception as e:
        print(f"❌ 读取文件时出错: {e}")
        return
    
    # 2. 清洗重复数据
    # 检查并删除重复的订单记录
    original_orders = len(order_df)
    order_df = order_df.drop_duplicates()
    cleaned_orders = len(order_df)
    
    if original_orders > cleaned_orders:
        print(f"✓ 删除了 {original_orders - cleaned_orders} 条重复订单记录")
    else:
        print("✓ 未发现重复订单记录")
    
    # 3. 转换金额到CNY并创建新列
    def convert_to_cny(row):
        amount = row['amount']
        currency = row['currency']
        return amount * CONVERSION_RATES.get(currency, 1.0)
    
    order_df['amount_cny'] = order_df.apply(convert_to_cny, axis=1)
    print("✓ 金额已转换为CNY")
    
    # 4. 合并订单数据和客户数据
    merged_df = pd.merge(order_df, customer_df, on='customer_id', how='left')
    print("✓ 订单数据和客户数据合并完成")
    
    # 5. 创建按地区统计的平均金额汇总表
    summary_df = merged_df.groupby('region')['amount_cny'].mean().reset_index()
    summary_df.columns = ['region', 'avg_amount_cny']
    print("✓ 按地区平均金额汇总表创建完成")
    
    # 6. 连接到SQLite数据库并写入数据
    try:
        conn = sqlite3.connect('merged_data.db')
        
        # 写入合并后的数据到'main_table'表
        merged_df.to_sql('main_table', conn, if_exists='replace', index=False)
        print("✓ 合并数据已写入到'main_table'表")
        
        # 写入汇总数据到'summary_table'表
        summary_df.to_sql('summary_table', conn, if_exists='replace', index=False)
        print("✓ 汇总数据已写入到'summary_table'表")
        
        # 验证数据写入
        cursor = conn.cursor()
        
        # 检查主表记录数
        cursor.execute("SELECT COUNT(*) FROM main_table")
        main_count = cursor.fetchone()[0]
        print(f"✓ 主表包含 {main_count} 条记录")
        
        # 检查汇总表记录数
        cursor.execute("SELECT COUNT(*) FROM summary_table")
        summary_count = cursor.fetchone()[0]
        print(f"✓ 汇总表包含 {summary_count} 条记录")
        
        # 显示汇总数据
        print("\n按地区平均金额汇总:")
        for row in cursor.execute("SELECT * FROM summary_table"):
            print(f"  地区: {row[0]}, 平均金额(CNY): {row[1]:.2f}")
        
        conn.close()
        print("\n✅ 所有操作完成！数据库文件 'merged_data.db' 已创建")
        
    except Exception as e:
        print(f"❌ 数据库操作出错: {e}")

def query_database():
    """
    查询数据库并显示结果的辅助函数
    """
    try:
        conn = sqlite3.connect('merged_data.db')
        cursor = conn.cursor()
        
        print("\n📊 数据库查询结果:")
        
        print("\n1. 主表前5条记录:")
        cursor.execute("SELECT * FROM main_table LIMIT 5")
        columns = [description[0] for description in cursor.description]
        print("   " + " | ".join(columns))
        for row in cursor.fetchall():
            formatted_row = [str(x) if not isinstance(x, float) else f"{x:.2f}" for x in row]
            print("   " + " | ".join(formatted_row))
        
        print("\n2. 按地区平均金额汇总:")
        cursor.execute("SELECT * FROM summary_table")
        for row in cursor.fetchall():
            print(f"  地区: {row[0]}, 平均金额(CNY): {row[1]:.2f}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 查询数据库时出错: {e}")

if __name__ == "__main__":
    print("🚀 开始执行数据清洗和合并任务...")
    print("=" * 50)
    
    clean_and_merge()
    
    # 显示查询结果
    query_database()
    
    print("\n" + "=" * 50)
    print("🎉 脚本执行完成！")