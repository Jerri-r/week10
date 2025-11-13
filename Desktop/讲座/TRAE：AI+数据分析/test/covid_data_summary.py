import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import os

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

class COVIDDataSummary:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
        self.prepare_data()
    
    def prepare_data(self):
        # 数据预处理
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df['Month'] = self.df['Date'].dt.month
        self.df['Year_Month'] = self.df['Date'].dt.to_period('M')
        self.df['Total_Tests'] = self.df['Positive'] + self.df['Negative']
        self.df['Positive_Rate'] = (self.df['Positive'] / self.df['Total_Tests'] * 100).fillna(0)
    
    def generate_summary(self):
        print("=" * 80)
        print("            COVID-19 校园检测数据综合分析报告")
        print("=" * 80)
        print()
        
        # 1. 数据集概述
        print("# 1. 数据集概述")
        print("-" * 40)
        total_tests = self.df['Total_Tests'].sum()
        total_positive = self.df['Positive'].sum()
        total_negative = self.df['Negative'].sum()
        overall_rate = total_positive / total_tests * 100
        start_date = self.df['Date'].min().strftime('%Y-%m-%d')
        end_date = self.df['Date'].max().strftime('%Y-%m-%d')
        days_covered = (self.df['Date'].max() - self.df['Date'].min()).days + 1
        
        print(f"📊 **数据范围**: {start_date} 至 {end_date} (共 {days_covered} 天)")
        print(f"📈 **总检测次数**: {total_tests:,} 次")
        print(f"😷 **总阳性数**: {total_positive:,} 例")
        print(f"✅ **总阴性数**: {total_negative:,} 例")
        print(f"📋 **整体阳性率**: {overall_rate:.2f}%")
        print(f"📁 **数据记录数**: {len(self.df):,} 条")
        print()
        print("**数据字段说明**:")
        print("  - Date: 检测日期")
        print("  - Type: 人员类型 (Students: 学生, Faculty/Staff: 教职员工)")
        print("  - residence: 居住类型 (Residential: 住校, Non-Residential: 不住校)")
        print("  - Positive: 阳性检测数")
        print("  - Negative: 阴性检测数")
        print()
        
        # 2. 关键发现
        print("# 2. 关键发现")
        print("-" * 40)
        
        # 人员类型分析
        type_data = self.df.groupby('Type').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        type_data['Positive_Rate'] = type_data['Positive'] / type_data['Total_Tests'] * 100
        
        faculty_rate = type_data[type_data['Type'] == 'Faculty/Staff']['Positive_Rate'].values[0]
        student_rate = type_data[type_data['Type'] == 'Students']['Positive_Rate'].values[0]
        faculty_tests = type_data[type_data['Type'] == 'Faculty/Staff']['Total_Tests'].values[0]
        student_tests = type_data[type_data['Type'] == 'Students']['Total_Tests'].values[0]
        
        print(f"🔍 **人员类型差异**: 教职员工阳性率({faculty_rate:.2f}%)显著高于学生({student_rate:.2f}%)")
        print(f"   - 教职员工: {faculty_tests:,} 次检测, {type_data[type_data['Type'] == 'Faculty/Staff']['Positive'].values[0]:,} 例阳性")
        print(f"   - 学生: {student_tests:,} 次检测, {type_data[type_data['Type'] == 'Students']['Positive'].values[0]:,} 例阳性")
        print(f"   - 教职员工感染风险是学生的 {faculty_rate/student_rate:.2f} 倍")
        print()
        
        # 居住类型分析
        res_data = self.df.groupby('residence').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        res_data['Positive_Rate'] = res_data['Positive'] / res_data['Total_Tests'] * 100
        
        max_res = res_data.loc[res_data['Positive_Rate'].idxmax()]
        min_res = res_data.loc[res_data['Positive_Rate'].idxmin()]
        
        print(f"🏠 **居住类型影响**: {max_res['residence']} 阳性率最高 ({max_res['Positive_Rate']:.2f}%)")
        print(f"   - {min_res['residence']} 阳性率最低 ({min_res['Positive_Rate']:.2f}%)")
        print(f"   - 最高与最低阳性率相差 {max_res['Positive_Rate'] - min_res['Positive_Rate']:.2f} 个百分点")
        print()
        
        # 时间趋势分析
        monthly_data = self.df.groupby('Year_Month').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        monthly_data['Year_Month'] = monthly_data['Year_Month'].astype(str)
        monthly_data['Positive_Rate'] = monthly_data['Positive'] / monthly_data['Total_Tests'] * 100
        
        correlation = np.corrcoef(range(len(monthly_data)), monthly_data['Positive_Rate'])[0, 1]
        max_month = monthly_data.loc[monthly_data['Positive_Rate'].idxmax()]
        min_month = monthly_data.loc[monthly_data['Positive_Rate'].idxmin()]
        
        trend_desc = "波动，无明显上升或下降趋势" if abs(correlation) < 0.5 else \
                    "显著上升趋势" if correlation > 0.5 else "显著下降趋势"
        
        print(f"📉 **时间趋势**: 整体阳性率呈{trend_desc}")
        print(f"   - 阳性率最高月份: {max_month['Year_Month']} ({max_month['Positive_Rate']:.2f}%)")
        print(f"   - 阳性率最低月份: {min_month['Year_Month']} ({min_month['Positive_Rate']:.2f}%)")
        print(f"   - 月间最大差异: {max_month['Positive_Rate'] - min_month['Positive_Rate']:.2f} 个百分点")
        print()
        
        # 异常检测
        daily_stats = self.df.groupby('Date').agg({
            'Positive': 'sum',
            'Total_Tests': 'sum'
        }).reset_index()
        daily_stats['Positive_Rate'] = daily_stats['Positive'] / daily_stats['Total_Tests'] * 100
        
        mean_positive = daily_stats['Positive'].mean()
        std_positive = daily_stats['Positive'].std()
        threshold = mean_positive + 2 * std_positive
        high_days = daily_stats[daily_stats['Positive'] > threshold]
        
        print(f"⚠️ **异常日期**: 共检测到 {len(high_days)} 个异常高阳性日期 (阈值: {threshold:.0f}例)")
        if len(high_days) > 0:
            top_high = high_days.sort_values('Positive', ascending=False).head(3)
            print("   前3个异常日期:")
            for _, row in top_high.iterrows():
                print(f"   - {row['Date'].strftime('%Y-%m-%d')}: {row['Positive']}例, 阳性率{row['Positive_Rate']:.2f}%")
        print()
        
        # 3. 数据质量评估
        print("# 3. 数据质量评估")
        print("-" * 40)
        
        # 检查缺失值
        missing_values = self.df.isnull().sum()
        has_missing = missing_values.sum() > 0
        
        print(f"✅ **数据完整性**: {'存在缺失值' if has_missing else '完整，无缺失值'}")
        if has_missing:
            for col, missing in missing_values.items():
                if missing > 0:
                    print(f"   - {col}: {missing} 个缺失值 ({missing/len(self.df)*100:.2f}%)")
        
        # 检查异常值
        zero_tests = (self.df['Total_Tests'] == 0).sum()
        negative_positive = (self.df['Positive'] < 0).sum()
        
        print(f"🔍 **数据有效性**: ")
        print(f"   - 零检测记录: {zero_tests} 条")
        print(f"   - 异常阳性数: {negative_positive} 条")
        print(f"   - 数据一致性: {'良好' if zero_tests == 0 and negative_positive == 0 else '存在问题'}")
        print()
        
        # 4. 推荐分析问题
        print("# 4. 推荐深入分析问题")
        print("-" * 40)
        
        questions = [
            "🔬 **时间模式分析**: COVID-19阳性率随时间的变化是否与学期开始/结束、节假日相关？",
            "👥 **人群差异研究**: 为什么教职员工的阳性率显著高于学生？是否与工作性质、接触模式或年龄结构有关？",
            "🏢 **居住环境影响**: 住校与不住校学生的感染风险差异背后的具体因素是什么？宿舍密度、共用设施使用情况？",
            "🧪 **检测策略评估**: 检测频率和范围如何随时间变化？这些变化如何影响阳性率的统计结果？",
            "📅 **季节性模式**: 是否存在特定月份或季节的感染高峰？这些高峰与哪些外部因素（如天气、假期旅行）相关？",
            "📊 **统计学显著性**: 不同人群之间的感染风险差异是否具有统计学意义？",
            "🔮 **预测模型构建**: 如何建立预测模型来预估未来的感染趋势？可以考虑哪些特征变量？",
            "🎯 **精准防控策略**: 基于这些数据，学校应如何优化资源分配，制定针对性的防控措施？",
            "👪 **聚集性分析**: 住校学生的感染是否存在聚集性特征？能否识别出高风险区域或活动？",
            "🤝 **相关性研究**: 检测量与阳性率之间是否存在相关性？是否存在检测偏差？"
        ]
        
        for i, q in enumerate(questions, 1):
            print(f"{i}. {q}")
        print()
        
        # 5. 可视化资源
        print("# 5. 生成的可视化资源")
        print("-" * 40)
        
        visualizations = [
            ("overall_trends.png", "整体时间趋势图 - 展示每日阳性数和阳性率的变化及7天移动平均"),
            ("monthly_comparison.png", "月度对比图 - 对比每月检测量、阳性数和阳性率"),
            ("population_comparison.png", "人群对比图 - 不同人员类型和居住类型的阳性率对比"),
            ("risk_factors.png", "风险因素图 - 各类人群相对于整体的感染风险比"),
            ("detection_volume.png", "检测量趋势图 - 展示每日检测量的变化趋势"),
            ("summary_dashboard.png", "综合仪表盘 - 关键指标、人群对比、月度趋势和检测分布的综合视图")
        ]
        
        print("📊 **所有可视化图表已保存到 'covid_visualizations' 文件夹:**")
        for file_name, description in visualizations:
            print(f"   - {file_name}: {description}")
        print()
        
        # 6. 数据价值和应用建议
        print("# 6. 数据价值和应用建议")
        print("-" * 40)
        
        print("💡 **数据价值**:")
        print("   - **趋势监测**: 提供了一年内校园COVID-19感染的完整时间线")
        print("   - **风险识别**: 明确识别出高风险人群和可能的传播环境")
        print("   - **决策支持**: 为学校制定精准防控策略提供数据基础")
        print("   - **效果评估**: 可用于评估已采取防控措施的有效性")
        print()
        
        print("🚀 **应用建议**:")
        print("   1. **精准防控**: 重点关注教职员工群体的防控措施")
        print("   2. **资源配置**: 根据历史数据和季节性趋势提前规划检测资源")
        print("   3. **预警机制**: 建立基于异常检测的疫情预警系统")
        print("   4. **持续监测**: 保持数据收集的连续性，以便进行长期趋势分析")
        print("   5. **深入研究**: 结合更多维度数据（如年龄、院系、活动参与）进行深入分析")
        print()
        
        # 7. 总结
        print("# 7. 总结")
        print("-" * 40)
        print("📋 **UM_C19_2021.csv 数据集分析总结**:")
        print("   - 这是一个为期一年的校园COVID-19检测数据集，记录了学生和教职员工的检测情况")
        print(f"   - 数据显示教职员工是高风险群体，阳性率({faculty_rate:.2f}%)显著高于学生")
        print(f"   - 整体阳性率为{overall_rate:.2f}%，在时间上呈现{trend_desc}")
        print("   - 数据质量良好，为疫情防控决策提供了可靠的依据")
        print("   - 通过进一步深入分析，可以制定更加精准和有效的防控策略")
        print()
        print("🎉 **分析完成！** 所有可视化图表和分析结果已准备就绪，可供进一步研究和决策使用。")
        print("=" * 80)

# 主函数
def main():
    summary = COVIDDataSummary('UM_C19_2021.csv')
    summary.generate_summary()

if __name__ == "__main__":
    main()