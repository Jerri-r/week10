import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
from datetime import datetime

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
sns.set_style("whitegrid")
sns.set_palette("husl")

class COVIDVisualizer:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
        self.prepare_data()
        self.output_dir = 'covid_visualizations'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        print("数据准备完成，将生成可视化图表并保存到 covid_visualizations 文件夹")
    
    def prepare_data(self):
        # 数据预处理
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df['Month'] = self.df['Date'].dt.month
        self.df['Year_Month'] = self.df['Date'].dt.to_period('M')
        self.df['Total_Tests'] = self.df['Positive'] + self.df['Negative']
        self.df['Positive_Rate'] = (self.df['Positive'] / self.df['Total_Tests'] * 100).fillna(0)
    
    def plot_overall_trends(self):
        # 1. 整体时间趋势图
        plt.figure(figsize=(14, 7))
        
        # 按日期汇总数据
        daily_data = self.df.groupby('Date').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum',
            'Positive_Rate': 'mean'
        }).reset_index()
        
        # 计算7天移动平均
        daily_data['Positive_SMA7'] = daily_data['Positive'].rolling(window=7).mean()
        daily_data['Positive_Rate_SMA7'] = daily_data['Positive_Rate'].rolling(window=7).mean()
        
        # 绘制双Y轴图表
        ax1 = plt.subplot(111)
        ax2 = ax1.twinx()
        
        ax1.bar(daily_data['Date'], daily_data['Positive'], alpha=0.3, color='red', label='每日阳性数')
        ax1.plot(daily_data['Date'], daily_data['Positive_SMA7'], 'r-', linewidth=2, label='7天移动平均')
        ax1.set_ylabel('阳性病例数', fontsize=12)
        ax1.set_ylim(0, daily_data['Positive'].max() * 1.2)
        
        ax2.plot(daily_data['Date'], daily_data['Positive_Rate_SMA7'], 'b-', linewidth=2, label='阳性率7天移动平均')
        ax2.set_ylabel('阳性率 (%)', fontsize=12, color='blue')
        ax2.tick_params(axis='y', labelcolor='blue')
        ax2.set_ylim(0, daily_data['Positive_Rate'].max() * 1.2)
        
        plt.title('COVID-19 阳性病例数和阳性率时间趋势', fontsize=14)
        plt.grid(True, alpha=0.3)
        
        # 合并图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/overall_trends.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_monthly_comparison(self):
        # 2. 月度对比图
        monthly_data = self.df.groupby('Year_Month').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        monthly_data['Year_Month'] = monthly_data['Year_Month'].astype(str)
        monthly_data['Positive_Rate'] = monthly_data['Positive'] / monthly_data['Total_Tests'] * 100
        
        plt.figure(figsize=(14, 8))
        
        # 月度检测量和阳性数
        plt.subplot(2, 1, 1)
        x = np.arange(len(monthly_data))
        width = 0.35
        
        plt.bar(x - width/2, monthly_data['Total_Tests'], width, label='检测量', color='skyblue')
        plt.bar(x + width/2, monthly_data['Positive'], width, label='阳性数', color='coral')
        
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('数量', fontsize=12)
        plt.title('月度检测量和阳性病例数', fontsize=14)
        plt.xticks(x, monthly_data['Year_Month'], rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3, axis='y')
        
        # 月度阳性率
        plt.subplot(2, 1, 2)
        plt.plot(monthly_data['Year_Month'], monthly_data['Positive_Rate'], 'o-', linewidth=2, color='purple')
        
        for i, rate in enumerate(monthly_data['Positive_Rate']):
            plt.text(i, rate + 0.1, f'{rate:.1f}%', ha='center', fontsize=9)
        
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('阳性率 (%)', fontsize=12)
        plt.title('月度阳性率变化', fontsize=14)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/monthly_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_population_comparison(self):
        # 3. 人群对比图
        plt.figure(figsize=(14, 7))
        
        # 按人员类型统计
        type_data = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_data['Positive_Rate'] = type_data['Positive'] / type_data['Total_Tests'] * 100
        
        # 按居住类型统计
        res_data = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_data['Positive_Rate'] = res_data['Positive'] / res_data['Total_Tests'] * 100
        
        # 人员类型对比
        plt.subplot(1, 2, 1)
        bars = plt.bar(type_data['Type'], type_data['Positive_Rate'], color=['orange', 'green'])
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{height:.2f}%', ha='center', va='bottom')
        
        plt.title('不同人员类型的阳性率', fontsize=14)
        plt.ylabel('阳性率 (%)', fontsize=12)
        plt.ylim(0, max(type_data['Positive_Rate']) * 1.2)
        plt.grid(True, alpha=0.3, axis='y')
        
        # 居住类型对比
        plt.subplot(1, 2, 2)
        bars = plt.bar(res_data['residence'], res_data['Positive_Rate'], color=['red', 'blue', 'purple'])
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{height:.2f}%', ha='center', va='bottom')
        
        plt.title('不同居住类型的阳性率', fontsize=14)
        plt.ylabel('阳性率 (%)', fontsize=12)
        plt.ylim(0, max(res_data['Positive_Rate']) * 1.2)
        plt.xticks(rotation=15, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/population_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_risk_factors(self):
        # 4. 风险因素可视化
        # 计算相对风险
        overall_rate = self.df['Positive'].sum() / self.df['Total_Tests'].sum()
        
        # 人员类型相对风险
        type_risk = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_risk['Risk_Ratio'] = (type_risk['Positive'] / type_risk['Total_Tests']) / overall_rate
        
        # 居住类型相对风险
        res_risk = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_risk['Risk_Ratio'] = (res_risk['Positive'] / res_risk['Total_Tests']) / overall_rate
        
        plt.figure(figsize=(14, 7))
        
        # 人员类型相对风险
        plt.subplot(1, 2, 1)
        bars = plt.bar(type_risk['Type'], type_risk['Risk_Ratio'], color=['orange', 'green'])
        
        # 添加参考线
        plt.axhline(y=1, color='gray', linestyle='--', alpha=0.7)
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                    f'{height:.2f}x', ha='center', va='bottom')
        
        plt.title('人员类型相对风险 (相对于整体)', fontsize=14)
        plt.ylabel('风险比', fontsize=12)
        plt.ylim(0, max(type_risk['Risk_Ratio']) * 1.2)
        plt.grid(True, alpha=0.3, axis='y')
        
        # 居住类型相对风险
        plt.subplot(1, 2, 2)
        bars = plt.bar(res_risk['residence'], res_risk['Risk_Ratio'], color=['red', 'blue', 'purple'])
        
        # 添加参考线
        plt.axhline(y=1, color='gray', linestyle='--', alpha=0.7)
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                    f'{height:.2f}x', ha='center', va='bottom')
        
        plt.title('居住类型相对风险 (相对于整体)', fontsize=14)
        plt.ylabel('风险比', fontsize=12)
        plt.ylim(0, max(res_risk['Risk_Ratio']) * 1.2)
        plt.xticks(rotation=15, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/risk_factors.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_detection_volume(self):
        # 5. 检测量趋势
        plt.figure(figsize=(14, 7))
        
        # 按日期汇总检测量
        daily_volume = self.df.groupby('Date')['Total_Tests'].sum().reset_index()
        
        # 计算7天移动平均
        daily_volume['Total_Tests_SMA7'] = daily_volume['Total_Tests'].rolling(window=7).mean()
        
        plt.bar(daily_volume['Date'], daily_volume['Total_Tests'], alpha=0.3, color='green', label='每日检测量')
        plt.plot(daily_volume['Date'], daily_volume['Total_Tests_SMA7'], 'g-', linewidth=2, label='7天移动平均')
        
        plt.title('COVID-19 检测量时间趋势', fontsize=14)
        plt.xlabel('日期', fontsize=12)
        plt.ylabel('检测量', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/detection_volume.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_summary_dashboard(self):
        # 6. 综合仪表盘
        plt.figure(figsize=(16, 12))
        
        # 计算关键指标
        total_tests = self.df['Total_Tests'].sum()
        total_positive = self.df['Positive'].sum()
        overall_rate = total_positive / total_tests * 100
        
        # 人员类型数据
        type_data = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_data['Positive_Rate'] = type_data['Positive'] / type_data['Total_Tests'] * 100
        
        # 月度趋势数据
        monthly_data = self.df.groupby('Year_Month').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        monthly_data['Year_Month'] = monthly_data['Year_Month'].astype(str)
        monthly_data['Positive_Rate'] = monthly_data['Positive'] / monthly_data['Total_Tests'] * 100
        
        # 1. 整体统计指标
        plt.subplot(2, 2, 1)
        metrics = [total_tests, total_positive, overall_rate]
        labels = ['总检测量', '总阳性数', '整体阳性率']
        values = [f'{total_tests:,}', f'{total_positive:,}', f'{overall_rate:.2f}%']
        
        bars = plt.bar(labels, metrics, color=['blue', 'red', 'purple'])
        plt.title('整体统计指标', fontsize=14)
        plt.xticks(rotation=0, ha='center')
        
        for i, (bar, value) in enumerate(zip(bars, values)):
            height = bar.get_height() if i != 2 else overall_rate
            plt.text(bar.get_x() + bar.get_width()/2., height + (metrics[0]/50 if i != 2 else 0.1),
                    value, ha='center', va='bottom')
        
        # 2. 人群阳性率对比
        plt.subplot(2, 2, 2)
        bars = plt.bar(type_data['Type'], type_data['Positive_Rate'], color=['orange', 'green'])
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{height:.2f}%', ha='center', va='bottom')
        
        plt.title('不同人群阳性率对比', fontsize=14)
        plt.ylabel('阳性率 (%)', fontsize=12)
        plt.grid(True, alpha=0.3, axis='y')
        
        # 3. 月度阳性率趋势
        plt.subplot(2, 2, 3)
        plt.plot(monthly_data['Year_Month'], monthly_data['Positive_Rate'], 'o-', linewidth=2, color='red')
        plt.title('月度阳性率趋势', fontsize=14)
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('阳性率 (%)', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        # 4. 检测量分布饼图
        plt.subplot(2, 2, 4)
        type_counts = self.df.groupby('Type')['Total_Tests'].sum()
        plt.pie(type_counts, labels=type_counts.index, autopct='%1.1f%%', startangle=90,
                colors=['orange', 'green'], explode=(0.05, 0))
        plt.title('检测量人群分布', fontsize=14)
        plt.axis('equal')
        
        plt.suptitle('COVID-19 校园检测数据综合仪表盘', fontsize=16, y=0.98)
        plt.tight_layout(rect=[0, 0, 1, 0.97])
        plt.savefig(f'{self.output_dir}/summary_dashboard.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_all_visualizations(self):
        # 生成所有可视化图表
        print("正在生成可视化图表...")
        self.plot_overall_trends()
        print("✓ 已生成整体趋势图")
        self.plot_monthly_comparison()
        print("✓ 已生成月度对比图")
        self.plot_population_comparison()
        print("✓ 已生成人群对比图")
        self.plot_risk_factors()
        print("✓ 已生成风险因素图")
        self.plot_detection_volume()
        print("✓ 已生成检测量趋势图")
        self.generate_summary_dashboard()
        print("✓ 已生成综合仪表盘")
        print(f"所有图表已保存到: {self.output_dir}")

# 主函数
def main():
    print("===== COVID-19校园数据可视化生成器 =====")
    visualizer = COVIDVisualizer('UM_C19_2021.csv')
    visualizer.generate_all_visualizations()
    print("\n===== 可视化完成 =====")
    print("建议下一步: 分析这些可视化结果，识别关键趋势和模式，并制定针对性的防控策略。")

if __name__ == "__main__":
    main()