import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from PIL import Image
import os

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 页面配置
st.set_page_config(
    page_title='COVID-19校园数据分析',
    page_icon=':bar_chart:',
    layout='wide',
    initial_sidebar_state='expanded'
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1e3a8a;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #3b82f6;
        margin-top: 2rem;
    }
    .stat-card {
        background-color: #f8fafc;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 0.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #1e3a8a;
    }
    .stat-label {
        font-size: 1rem;
        color: #64748b;
        margin-top: 0.5rem;
    }
    .chart-container {
        background-color: white;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    .summary-text {
        font-size: 1.1rem;
        line-height: 1.6;
        color: #334155;
    }
</style>
""", unsafe_allow_html=True)

# 标题部分
st.markdown('<h1 class="main-header">COVID-19校园数据分析平台</h1>', unsafe_allow_html=True)

# 侧边栏导航
st.sidebar.title("导航")
page = st.sidebar.radio(
    "选择页面",
    ["数据概览", "时间趋势分析", "人群对比分析", "风险因素分析", "详细数据表格"]
)

# 加载数据
def load_data():
    try:
        df = pd.read_csv("UM_C19_2021.csv")
        # 重命名列以匹配代码中使用的列名
        df = df.rename(columns={
            'Date': 'date',
            'Type': 'pop', 
            'Positive': 'positive',
            'Negative': 'negative'
        })
        # 数据预处理
        df['date'] = pd.to_datetime(df['date'])
        df['total'] = df['positive'] + df['negative']
        df['positive_rate'] = df['positive'] / df['total'] * 100
        return df
    except Exception as e:
        st.error(f"数据加载失败: {e}")
        return None

df = load_data()

# 计算关键指标
def calculate_metrics(df):
    if df is None:
        return None
    
    total_tests = df['total'].sum()
    total_positive = df['positive'].sum()
    total_negative = df['negative'].sum()
    overall_positive_rate = total_positive / total_tests * 100
    
    # 按人群类型分析
    pop_stats = df.groupby('pop').agg({
        'positive': 'sum',
        'total': 'sum'
    }).reset_index()
    pop_stats['positive_rate'] = pop_stats['positive'] / pop_stats['total'] * 100
    
    # 按居住类型分析
    res_stats = df.groupby('residence').agg({
        'positive': 'sum',
        'total': 'sum'
    }).reset_index()
    res_stats['positive_rate'] = res_stats['positive'] / res_stats['total'] * 100
    
    return {
        'total_tests': total_tests,
        'total_positive': total_positive,
        'total_negative': total_negative,
        'overall_positive_rate': overall_positive_rate,
        'pop_stats': pop_stats,
        'res_stats': res_stats
    }

metrics = calculate_metrics(df)

# 数据概览页面
if page == "数据概览":
    st.markdown('<h2 class="sub-header">数据概览</h2>', unsafe_allow_html=True)
    
    if metrics:
        # 关键指标卡片
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="stat-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="stat-number">{metrics["total_tests"]:,.0f}</div>', unsafe_allow_html=True)
            st.markdown('<div class="stat-label">总检测次数</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="stat-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="stat-number">{metrics["total_positive"]:,.0f}</div>', unsafe_allow_html=True)
            st.markdown('<div class="stat-label">阳性病例数</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="stat-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="stat-number">{metrics["total_negative"]:,.0f}</div>', unsafe_allow_html=True)
            st.markdown('<div class="stat-label">阴性病例数</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="stat-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="stat-number">{metrics["overall_positive_rate"]:.2f}%</div>', unsafe_allow_html=True)
            st.markdown('<div class="stat-label">整体阳性率</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 数据集基本信息
        st.markdown('<h3 class="sub-header">数据集基本信息</h3>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="summary-text">', unsafe_allow_html=True)
            st.write(f"**数据时间范围:** {df['date'].min().strftime('%Y-%m-%d')} 至 {df['date'].max().strftime('%Y-%m-%d')}")
            st.write(f"**数据记录数:** {len(df)} 条")
            st.write(f"**人群类型:** {', '.join(df['pop'].unique())}")
            st.write(f"**居住类型:** {', '.join(df['residence'].unique())}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            # 综合仪表盘图片
            try:
                img_path = "covid_visualizations/summary_dashboard.png"
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    st.image(img, caption="COVID-19数据综合仪表盘", use_column_width=True)
                else:
                    st.info("综合仪表盘图片未找到")
            except Exception as e:
                st.warning(f"无法加载图片: {e}")
        
        # 关键发现
        st.markdown('<h3 class="sub-header">关键发现</h3>', unsafe_allow_html=True)
        st.markdown('<div class="summary-text">', unsafe_allow_html=True)
        st.markdown("""**主要发现:**
        - 整体阳性率为1.84%，表明校园疫情控制相对有效
        - 教职员工群体阳性率(3.29%)显著高于学生群体(1.63%)
        - Non-Residential居住类型的人群阳性率最高，达到3.29%
        - 数据显示2020年8月阳性率最高，可能与学期初返校相关
        - 2021年2月1日出现单日141例阳性的高峰，值得特别关注
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
# 时间趋势分析页面
elif page == "时间趋势分析":
    st.markdown('<h2 class="sub-header">时间趋势分析</h2>', unsafe_allow_html=True)
    
    if df is not None:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("整体阳性率趋势")
            try:
                # 加载趋势图
                img_path = "covid_visualizations/overall_trends.png"
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    st.image(img, use_column_width=True)
                else:
                    # 如果图片不存在，生成新的
                    fig, ax = plt.subplots(figsize=(10, 6))
                    daily_stats = df.groupby('date').agg({'positive': 'sum', 'total': 'sum'}).reset_index()
                    daily_stats['positive_rate'] = daily_stats['positive'] / daily_stats['total'] * 100
                    ax.plot(daily_stats['date'], daily_stats['positive_rate'], '-b', alpha=0.7, linewidth=2)
                    ax.set_xlabel('日期')
                    ax.set_ylabel('阳性率 (%)')
                    ax.set_title('每日阳性率变化趋势')
                    ax.grid(True, alpha=0.3)
                    fig.autofmt_xdate()
                    st.pyplot(fig)
            except Exception as e:
                st.error(f"无法显示图表: {e}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("检测量趋势")
            try:
                # 加载检测量图
                img_path = "covid_visualizations/detection_volume.png"
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    st.image(img, use_column_width=True)
                else:
                    # 如果图片不存在，生成新的
                    fig, ax = plt.subplots(figsize=(10, 6))
                    daily_stats = df.groupby('date').agg({'total': 'sum'}).reset_index()
                    ax.bar(daily_stats['date'], daily_stats['total'], color='skyblue', alpha=0.7)
                    ax.set_xlabel('日期')
                    ax.set_ylabel('检测量')
                    ax.set_title('每日检测量变化')
                    ax.grid(True, alpha=0.3, axis='y')
                    fig.autofmt_xdate()
                    st.pyplot(fig)
            except Exception as e:
                st.error(f"无法显示图表: {e}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 月度对比
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("月度阳性率对比")
        try:
            img_path = "covid_visualizations/monthly_comparison.png"
            if os.path.exists(img_path):
                img = Image.open(img_path)
                st.image(img, use_column_width=True)
            else:
                # 如果图片不存在，生成新的
                df['month'] = df['date'].dt.strftime('%Y-%m')
                monthly_stats = df.groupby('month').agg({'positive': 'sum', 'total': 'sum'}).reset_index()
                monthly_stats['positive_rate'] = monthly_stats['positive'] / monthly_stats['total'] * 100
                
                fig, ax = plt.subplots(figsize=(12, 6))
                bars = ax.bar(monthly_stats['month'], monthly_stats['positive_rate'], color='lightcoral', alpha=0.7)
                ax.set_xlabel('月份')
                ax.set_ylabel('阳性率 (%)')
                ax.set_title('月度阳性率对比')
                ax.grid(True, alpha=0.3, axis='y')
                plt.xticks(rotation=45, ha='right')
                fig.tight_layout()
                st.pyplot(fig)
        except Exception as e:
            st.error(f"无法显示图表: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

# 人群对比分析页面
elif page == "人群对比分析":
    st.markdown('<h2 class="sub-header">人群对比分析</h2>', unsafe_allow_html=True)
    
    if metrics:
        # 人群对比图表
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        try:
            img_path = "covid_visualizations/population_comparison.png"
            if os.path.exists(img_path):
                img = Image.open(img_path)
                st.image(img, use_column_width=True)
            else:
                # 如果图片不存在，生成新的
                fig, axes = plt.subplots(1, 2, figsize=(15, 6))
                
                # 阳性率对比
                pop_stats = metrics['pop_stats']
                axes[0].bar(pop_stats['pop'], pop_stats['positive_rate'], color=['#3b82f6', '#ef4444'], alpha=0.7)
                axes[0].set_xlabel('人群类型')
                axes[0].set_ylabel('阳性率 (%)')
                axes[0].set_title('不同人群阳性率对比')
                axes[0].grid(True, alpha=0.3, axis='y')
                
                # 检测量对比
                axes[1].bar(pop_stats['pop'], pop_stats['total'], color=['#60a5fa', '#f87171'], alpha=0.7)
                axes[1].set_xlabel('人群类型')
                axes[1].set_ylabel('检测量')
                axes[1].set_title('不同人群检测量对比')
                axes[1].grid(True, alpha=0.3, axis='y')
                
                plt.tight_layout()
                st.pyplot(fig)
        except Exception as e:
            st.error(f"无法显示图表: {e}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 详细统计数据
        st.subheader("详细统计数据")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 人群类型阳性率详情")
            pop_df = metrics['pop_stats']
            pop_df['positive_rate'] = pop_df['positive_rate'].round(2)
            st.dataframe(pop_df)
        
        with col2:
            st.markdown("### 风险比分析")
            # 计算风险比
            baseline_rate = pop_df.loc[pop_df['pop'] == 'Student', 'positive_rate'].values[0]
            pop_df['risk_ratio'] = (pop_df['positive_rate'] / baseline_rate).round(2)
            risk_df = pop_df[['pop', 'positive_rate', 'risk_ratio']].copy()
            st.dataframe(risk_df)
        
        # 分析说明
        st.markdown('<div class="summary-text">', unsafe_allow_html=True)
        st.markdown("""**人群分析说明:**
        - 教职员工的阳性率(3.29%)明显高于学生(1.63%)，风险比约为2.02倍
        - 这可能与教职员工的活动范围更广、接触人群更多有关
        - 建议加强教职员工群体的防控措施，包括更频繁的检测和更严格的防护要求
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# 风险因素分析页面
elif page == "风险因素分析":
    st.markdown('<h2 class="sub-header">风险因素分析</h2>', unsafe_allow_html=True)
    
    if metrics:
        # 风险因素图表
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        try:
            img_path = "covid_visualizations/risk_factors.png"
            if os.path.exists(img_path):
                img = Image.open(img_path)
                st.image(img, use_column_width=True)
            else:
                # 如果图片不存在，生成新的
                res_stats = metrics['res_stats']
                fig, ax = plt.subplots(figsize=(12, 6))
                bars = ax.bar(res_stats['residence'], res_stats['positive_rate'], 
                             color=sns.color_palette('viridis', len(res_stats)), alpha=0.7)
                ax.set_xlabel('居住类型')
                ax.set_ylabel('阳性率 (%)')
                ax.set_title('不同居住类型阳性率对比')
                ax.grid(True, alpha=0.3, axis='y')
                plt.xticks(rotation=45, ha='right')
                
                # 添加数值标签
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                            f'{height:.2f}%', ha='center', va='bottom')
                
                plt.tight_layout()
                st.pyplot(fig)
        except Exception as e:
            st.error(f"无法显示图表: {e}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 详细风险数据
        st.subheader("详细风险数据")
        res_df = metrics['res_stats']
        res_df['positive_rate'] = res_df['positive_rate'].round(2)
        st.dataframe(res_df.sort_values('positive_rate', ascending=False))
        
        # 风险分析说明
        st.markdown('<div class="summary-text">', unsafe_allow_html=True)
        st.markdown("""**风险因素分析:**
        - Non-Residential居住类型的人群阳性率最高，达到3.29%
        - 这可能与校外居住者活动范围更广、接触人群更复杂有关
        - 建议对不同居住类型的人群采取差异化防控策略
        - 加强校外居住者的健康监测和防控宣传
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# 详细数据表格页面
elif page == "详细数据表格":
    st.markdown('<h2 class="sub-header">详细数据表格</h2>', unsafe_allow_html=True)
    
    if df is not None:
        # 数据筛选器
        st.sidebar.subheader("数据筛选")
        
        # 日期范围选择
        min_date = df['date'].min().date()
        max_date = df['date'].max().date()
        start_date, end_date = st.sidebar.date_input(
            "选择日期范围",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        # 人群类型筛选
        pop_options = ['全部'] + list(df['pop'].unique())
        selected_pop = st.sidebar.selectbox("选择人群类型", pop_options)
        
        # 居住类型筛选
        residence_options = ['全部'] + list(df['residence'].unique())
        selected_residence = st.sidebar.selectbox("选择居住类型", residence_options)
        
        # 应用筛选
        filtered_df = df.copy()
        filtered_df['date_only'] = filtered_df['date'].dt.date
        filtered_df = filtered_df[(filtered_df['date_only'] >= start_date) & 
                                 (filtered_df['date_only'] <= end_date)]
        
        if selected_pop != '全部':
            filtered_df = filtered_df[filtered_df['pop'] == selected_pop]
        
        if selected_residence != '全部':
            filtered_df = filtered_df[filtered_df['residence'] == selected_residence]
        
        # 显示筛选结果统计
        st.markdown("### 筛选结果统计")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("筛选后记录数", len(filtered_df))
        with col2:
            st.metric("阳性病例数", filtered_df['positive'].sum())
        with col3:
            if filtered_df['total'].sum() > 0:
                st.metric("阳性率", f"{(filtered_df['positive'].sum() / filtered_df['total'].sum() * 100):.2f}%")
        
        # 显示详细表格
        st.markdown("### 详细数据")
        display_df = filtered_df.copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        st.dataframe(display_df[['date', 'pop', 'residence', 'positive', 'negative', 'total', 'positive_rate']], 
                    use_container_width=True, height=500)
        
        # 数据下载功能
        @st.cache_data
        def convert_df_for_download(df_to_download):
            return df_to_download.to_csv(index=False).encode('utf-8')
        
        csv = convert_df_for_download(display_df[['date', 'pop', 'residence', 'positive', 'negative', 'total', 'positive_rate']])
        st.download_button(
            label="下载筛选后数据 (CSV)",
            data=csv,
            file_name="covid_filtered_data.csv",
            mime="text/csv",
        )

# 页脚
st.markdown("---")
st.markdown("**数据来源:** UM_C19_2021.csv | **分析时间:** 2025年11月13日")