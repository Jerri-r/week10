import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

class COVIDDataAnalyzer:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
        self.prepare_data()
        print("数据集已加载并预处理完成！")
    
    def prepare_data(self):
        # 转换日期格式
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        # 添加额外的时间特征
        self.df['Month'] = self.df['Date'].dt.month
        self.df['Year_Month'] = self.df['Date'].dt.to_period('M')
        self.df['Total_Tests'] = self.df['Positive'] + self.df['Negative']
        self.df['Positive_Rate'] = (self.df['Positive'] / self.df['Total_Tests'] * 100).fillna(0)
    
    def basic_statistics(self):
        print("\n=== 基本统计信息 ===")
        print(f"数据时间范围: {self.df['Date'].min().strftime('%Y-%m-%d')} 至 {self.df['Date'].max().strftime('%Y-%m-%d')}")
        print(f"覆盖天数: {(self.df['Date'].max() - self.df['Date'].min()).days + 1} 天")
        print(f"总检测次数: {self.df['Total_Tests'].sum():,}")
        print(f"总阳性数: {self.df['Positive'].sum():,}")
        print(f"总阴性数: {self.df['Negative'].sum():,}")
        print(f"整体阳性率: {self.df['Positive'].sum() / self.df['Total_Tests'].sum() * 100:.2f}%")
    
    def population_analysis(self):
        print("\n=== 人群分析 ===")
        # 按人员类型分析
        type_stats = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_stats['Positive_Rate'] = type_stats['Positive'] / type_stats['Total_Tests'] * 100
        
        print("\n按人员类型统计:")
        for _, row in type_stats.iterrows():
            print(f"  {row['Type']}: 检测 {row['Total_Tests']:,} 次, 阳性 {row['Positive']:,} 例, 阳性率 {row['Positive_Rate']:.2f}%")
        
        # 按居住类型分析
        res_stats = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_stats['Positive_Rate'] = res_stats['Positive'] / res_stats['Total_Tests'] * 100
        
        print("\n按居住类型统计:")
        for _, row in res_stats.iterrows():
            print(f"  {row['residence']}: 检测 {row['Total_Tests']:,} 次, 阳性 {row['Positive']:,} 例, 阳性率 {row['Positive_Rate']:.2f}%")
    
    def time_trend_analysis(self):
        print("\n=== 时间趋势分析 ===")
        
        # 按月统计
        monthly_stats = self.df.groupby('Year_Month').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        monthly_stats['Year_Month'] = monthly_stats['Year_Month'].astype(str)
        monthly_stats['Positive_Rate'] = monthly_stats['Positive'] / monthly_stats['Total_Tests'] * 100
        
        print("\n月度阳性率趋势:")
        for _, row in monthly_stats.iterrows():
            print(f"  {row['Year_Month']}: 阳性率 {row['Positive_Rate']:.2f}%")
        
        # 找出最高和最低阳性率的月份
        max_rate_month = monthly_stats.loc[monthly_stats['Positive_Rate'].idxmax()]
        min_rate_month = monthly_stats.loc[monthly_stats['Positive_Rate'].idxmin()]
        
        print(f"\n阳性率最高的月份: {max_rate_month['Year_Month']} ({max_rate_month['Positive_Rate']:.2f}%)")
        print(f"阳性率最低的月份: {min_rate_month['Year_Month']} ({min_rate_month['Positive_Rate']:.2f}%)")
    
    def risk_factor_analysis(self):
        print("\n=== 风险因素分析 ===")
        
        # 计算不同人群的相对风险
        overall_rate = self.df['Positive'].sum() / self.df['Total_Tests'].sum()
        
        # 人员类型相对风险
        type_risk = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_risk['Risk_Ratio'] = (type_risk['Positive'] / type_risk['Total_Tests']) / overall_rate
        
        print("\n人员类型相对风险(相对于整体):")
        for _, row in type_risk.iterrows():
            print(f"  {row['Type']}: 风险比 {row['Risk_Ratio']:.2f}x")
        
        # 居住类型相对风险
        res_risk = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_risk['Risk_Ratio'] = (res_risk['Positive'] / res_risk['Total_Tests']) / overall_rate
        
        print("\n居住类型相对风险(相对于整体):")
        for _, row in res_risk.iterrows():
            print(f"  {row['residence']}: 风险比 {row['Risk_Ratio']:.2f}x")
    
    def outbreak_detection(self):
        print("\n=== 异常检测分析 ===")
        
        # 计算每天的总阳性数和阳性率
        daily_stats = self.df.groupby('Date').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        daily_stats['Positive_Rate'] = daily_stats['Positive'] / daily_stats['Total_Tests'] * 100
        
        # 检测阳性数异常高的日期（超过平均值的2倍标准差）
        mean_positive = daily_stats['Positive'].mean()
        std_positive = daily_stats['Positive'].std()
        threshold = mean_positive + 2 * std_positive
        
        high_positive_days = daily_stats[daily_stats['Positive'] > threshold].sort_values('Positive', ascending=False)
        
        print(f"\n异常高阳性日期（阈值: {threshold:.0f}例）:")
        if not high_positive_days.empty:
            for _, row in high_positive_days.head(5).iterrows():
                print(f"  {row['Date'].strftime('%Y-%m-%d')}: {row['Positive']} 例, 阳性率 {row['Positive_Rate']:.2f}%")
        else:
            print("  未检测到异常高阳性日期")
    
    def key_findings(self):
        print("\n=== 关键发现 ===")
        
        # 1. 人群差异
        type_stats = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_stats['Positive_Rate'] = type_stats['Positive'] / type_stats['Total_Tests'] * 100
        
        faculty_rate = type_stats[type_stats['Type'] == 'Faculty/Staff']['Positive_Rate'].values[0]
        student_rate = type_stats[type_stats['Type'] == 'Students']['Positive_Rate'].values[0]
        
        if faculty_rate > student_rate:
            print(f"1. 教职员工阳性率({faculty_rate:.2f}%)显著高于学生({student_rate:.2f}%)")
        else:
            print(f"1. 学生阳性率({student_rate:.2f}%)显著高于教职员工({faculty_rate:.2f}%)")
        
        # 2. 居住类型影响
        res_stats = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_stats['Positive_Rate'] = res_stats['Positive'] / res_stats['Total_Tests'] * 100
        
        max_res_rate = res_stats.loc[res_stats['Positive_Rate'].idxmax()]
        min_res_rate = res_stats.loc[res_stats['Positive_Rate'].idxmin()]
        
        print(f"2. {max_res_rate['residence']}的阳性率({max_res_rate['Positive_Rate']:.2f}%)最高，")
        print(f"   {min_res_rate['residence']}的阳性率({min_res_rate['Positive_Rate']:.2f}%)最低")
        
        # 3. 时间趋势
        monthly_stats = self.df.groupby('Year_Month').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        monthly_stats['Positive_Rate'] = monthly_stats['Positive'] / monthly_stats['Total_Tests'] * 100
        
        # 判断趋势
        correlation = np.corrcoef(range(len(monthly_stats)), monthly_stats['Positive_Rate'])[0, 1]
        if correlation > 0.5:
            print("3. 整体趋势显示阳性率随时间显著上升")
        elif correlation < -0.5:
            print("3. 整体趋势显示阳性率随时间显著下降")
        else:
            print("3. 阳性率随时间波动，无明显上升或下降趋势")
    
    def recommended_questions(self):
        print("\n=== 推荐分析问题 ===")
        questions = [
            "1. COVID-19阳性率随时间如何变化？是否与学期开始/结束或节假日相关？",
            "2. 教职员工阳性率高于学生的原因是什么？是否与工作性质或接触模式有关？",
            "3. 住校学生和不住校学生的感染风险差异背后的因素是什么？",
            "4. 检测策略如何随时间变化？检测频率是否影响了阳性率的统计？",
            "5. 是否存在特定月份或季节的感染高峰？这些高峰与哪些外部因素相关？",
            "6. 不同人群的感染风险差异是否具有统计学意义？",
            "7. 如何建立预测模型来预估未来的感染趋势？",
            "8. 基于这些数据，学校应如何优化资源分配进行精准防控？",
            "9. 住校学生的感染是否存在聚集性特征？",
            "10. 检测量与阳性率之间是否存在相关性？"        ]
        
        for q in questions:
            print(q)

# 主函数
def main():
    print("===== COVID-19校园数据综合分析 =====")
    analyzer = COVIDDataAnalyzer('UM_C19_2021.csv')
    
    # 执行各项分析
    analyzer.basic_statistics()
    analyzer.population_analysis()
    analyzer.time_trend_analysis()
    analyzer.risk_factor_analysis()
    analyzer.outbreak_detection()
    analyzer.key_findings()
    analyzer.recommended_questions()
    
    print("\n===== 分析完成 =====")
    print("建议下一步: 创建可视化图表来直观展示这些发现，特别是时间趋势和人群差异。")

if __name__ == "__main__":
    main()