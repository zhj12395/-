import pandas as pd
import os

def load_house_data(filename='房源数据_带距离.csv'):
    """加载房源数据"""
    if os.path.exists(filename):
        df = pd.read_csv(filename, encoding='utf-8-sig')
        return df
    else:
        # 如果不存在带距离的文件，尝试加载原始文件
        if os.path.exists('房源数据.csv'):
            df = pd.read_csv('房源数据.csv', encoding='utf-8-sig')
            return df
        else:
            print("错误：未找到房源数据文件")
            return None

def generate_report(df):
    """生成分析报告"""
    report = []
    
    # 报告标题
    report.append("="*60)
    report.append("                房源信息分析报告")
    report.append("="*60)
    report.append(f"生成时间：{pd.Timestamp.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
    report.append("")
    
    # 一、数据概览
    report.append("【一、数据概览】")
    report.append(f"  • 房源总数：{len(df)} 套")
    report.append(f"  • 价格范围：{df['价格'].min()}万 - {df['价格'].max()}万")
    report.append(f"  • 平均价格：{df['价格'].mean():.1f}万")
    report.append(f"  • 面积范围：{df['面积'].min()}㎡ - {df['面积'].max()}㎡")
    report.append(f"  • 平均面积：{df['面积'].mean():.1f}㎡")
    report.append(f"  • 平均单价：{(df['价格'].mean() * 10000 / df['面积'].mean()):.0f}元/㎡")
    report.append("")
    
    # 二、区域分布分析
    report.append("【二、区域分布分析】")
    area_counts = df['区域'].value_counts()
    total = len(df)
    for area, count in area_counts.items():
        avg_price = df[df['区域'] == area]['价格'].mean()
        avg_area = df[df['区域'] == area]['面积'].mean()
        percentage = (count / total) * 100
        report.append(f"  • {area}：{count}套（占比 {percentage:.1f}%），均价 {avg_price:.1f}万，平均面积 {avg_area:.1f}㎡")
    report.append("")
    
    # 三、户型分析
    report.append("【三、户型分析】")
    layout_counts = df['户型'].value_counts()
    for layout, count in layout_counts.items():
        avg_price = df[df['户型'] == layout]['价格'].mean()
        report.append(f"  • {layout}：{count}套，均价 {avg_price:.1f}万")
    report.append("")
    
    # 四、价格区间分析
    report.append("【四、价格区间分析】")
    bins = [0, 200, 300, 400, 500, float('inf')]
    labels = ['200万以下', '200-300万', '300-400万', '400-500万', '500万以上']
    df['价格区间'] = pd.cut(df['价格'], bins=bins, labels=labels)
    price_counts = df['价格区间'].value_counts().sort_index()
    for interval, count in price_counts.items():
        percentage = (count / total) * 100
        report.append(f"  • {interval}：{count}套（占比 {percentage:.1f}%）")
    report.append("")
    
    # 五、工作地点周边房源分析
    if '距离工作地点(km)' in df.columns:
        report.append("【五、工作地点周边房源分析】")
        report.append("  工作地点坐标：(39.9042, 116.4074)")
        report.append("  分析范围：5公里")
        report.append("")
        
        nearby_5km = df[df['距离工作地点(km)'] <= 5]
        nearby_10km = df[(df['距离工作地点(km)'] > 5) & (df['距离工作地点(km)'] <= 10)]
        far_10km = df[df['距离工作地点(km)'] > 10]
        
        report.append(f"  • 5公里内：{len(nearby_5km)}套，均价 {nearby_5km['价格'].mean():.1f}万")
        report.append(f"  • 5-10公里：{len(nearby_10km)}套，均价 {nearby_10km['价格'].mean():.1f}万")
        report.append(f"  • 10公里外：{len(far_10km)}套，均价 {far_10km['价格'].mean():.1f}万")
        report.append("")
        
        report.append("  【5公里内房源详情】")
        nearby_sorted = nearby_5km.sort_values('距离工作地点(km)')
        for _, row in nearby_sorted.iterrows():
            report.append(f"    [{row['距离工作地点(km)']:.2f}km] {row['标题']}")
            report.append(f"        位置：{row['区域']}-{row['街道']} | 价格：{row['价格']}万 | 面积：{row['面积']}㎡ | {row['户型']}")
    report.append("")
    
    # 六、装修情况分析
    report.append("【六、装修情况分析】")
    decoration_counts = df['装修'].value_counts()
    for deco, count in decoration_counts.items():
        avg_price = df[df['装修'] == deco]['价格'].mean()
        report.append(f"  • {deco}：{count}套，均价 {avg_price:.1f}万")
    report.append("")
    
    # 七、楼层分布分析
    report.append("【七、楼层分布分析】")
    floor_counts = df['楼层'].value_counts()
    for floor, count in floor_counts.items():
        avg_price = df[df['楼层'] == floor]['价格'].mean()
        report.append(f"  • {floor}：{count}套，均价 {avg_price:.1f}万")
    report.append("")
    
    # 八、结论与建议
    report.append("【八、结论与建议】")
    report.append(f"  1. 房源分布：根据数据分析，房源主要集中在{area_counts.index[0]}区域，占比{(area_counts.iloc[0]/total*100):.1f}%。")
    report.append(f"  2. 价格水平：整体均价{df['价格'].mean():.1f}万，单价约{(df['价格'].mean() * 10000 / df['面积'].mean()):.0f}元/㎡。")
    if '距离工作地点(km)' in df.columns:
        report.append(f"  3. 通勤便利：工作地点5公里内有{len(nearby_5km)}套房源可供选择。")
    report.append("  4. 投资建议：建议优先考虑交通便利、配套完善的区域，关注性价比高的房源。")
    report.append("")
    
    report.append("="*60)
    report.append("                    报告结束")
    report.append("="*60)
    
    return '\n'.join(report)

def save_report(report, filename='房源分析报告.txt'):
    """保存报告到文件"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"分析报告已保存到 {filename}")

def main():
    """主函数"""
    print("="*50)
    print("      房源分析报告生成程序")
    print("="*50)
    
    # 加载数据
    df = load_house_data()
    if df is None:
        return
    
    # 生成报告
    print("正在生成分析报告...")
    report = generate_report(df)
    
    # 保存报告
    save_report(report)
    
    # 打印报告预览
    print("\n报告预览：")
    lines = report.split('\n')
    for i, line in enumerate(lines[:30]):
        line = line.replace('•', '-')
        print(line)
    if len(lines) > 30:
        print("...")

if __name__ == "__main__":
    main()