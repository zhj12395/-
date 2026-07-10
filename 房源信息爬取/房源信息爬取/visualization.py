import pandas as pd
import folium
from folium.plugins import HeatMap, MarkerCluster
from folium import Circle
import webbrowser
import os

# 工作地点坐标（示例：北京市中心）
WORK_LOCATION = (39.9042, 116.4074)  # 天安门坐标
WORK_RADIUS = 5  # 工作地点周边5公里范围

def load_house_data(filename='房源数据.csv'):
    """加载房源数据"""
    if os.path.exists(filename):
        df = pd.read_csv(filename, encoding='utf-8-sig')
        print(f"成功加载 {len(df)} 条房源数据")
        return df
    else:
        print(f"错误：未找到文件 {filename}")
        return None

def calculate_distance(lat1, lon1, lat2, lon2):
    """计算两点之间的距离（单位：公里）"""
    from math import radians, sin, cos, sqrt, atan2
    R = 6371  # 地球半径（公里）
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2) * sin(dlat/2) + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2) * sin(dlon/2)
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    distance = R * c
    return distance

def create_map(df):
    """创建地图可视化"""
    # 先计算所有房源到工作地点的距离
    df['距离工作地点(km)'] = df.apply(lambda row: calculate_distance(
        WORK_LOCATION[0], WORK_LOCATION[1], row['latitude'], row['longitude']
    ), axis=1)
    
    # 创建地图，以工作地点为中心
    m = folium.Map(location=WORK_LOCATION, zoom_start=11, tiles='OpenStreetMap')
    
    # 添加工作地点标记
    folium.Marker(
        location=WORK_LOCATION,
        popup='工作地点',
        icon=folium.Icon(color='red', icon='briefcase', prefix='fa')
    ).add_to(m)
    
    # 添加工作地点周边范围圆
    Circle(
        location=WORK_LOCATION,
        radius=WORK_RADIUS * 1000,  # 转换为米
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.1,
        popup=f'工作地点周边{WORK_RADIUS}公里范围'
    ).add_to(m)
    
    # 创建标记聚类
    marker_cluster = MarkerCluster().add_to(m)
    
    # 添加房源标记
    for _, row in df.iterrows():
        distance = row['距离工作地点(km)']
        
        # 根据距离设置颜色
        if distance <= WORK_RADIUS:
            color = 'green'
            icon = 'home'
        elif distance <= WORK_RADIUS * 2:
            color = 'orange'
            icon = 'home'
        else:
            color = 'blue'
            icon = 'home'
        
        # 弹出信息
        popup_html = f"""
        <div style="width: 200px;">
        <strong>{row['标题']}</strong><br>
        <strong>价格：</strong>{row['价格']}万<br>
        <strong>面积：</strong>{row['面积']}㎡<br>
        <strong>户型：</strong>{row['户型']}<br>
        <strong>区域：</strong>{row['区域']}-{row['街道']}<br>
        <strong>朝向：</strong>{row['朝向']}<br>
        <strong>楼层：</strong>{row['楼层']}<br>
        <strong>装修：</strong>{row['装修']}<br>
        <strong>距工作地：</strong>{round(distance, 2)}公里<br>
        </div>
        """
        
        folium.Marker(
            location=(row['latitude'], row['longitude']),
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color=color, icon=icon, prefix='fa')
        ).add_to(marker_cluster)
    
    # 添加热力图图层
    heat_data = [[row['latitude'], row['longitude']] for _, row in df.iterrows()]
    HeatMap(heat_data, radius=15, gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)
    
    return m

def save_map(m, filename='房源地图.html'):
    """保存地图到HTML文件"""
    m.save(filename)
    print(f"地图已保存到 {filename}")
    return filename

def show_statistics(df):
    """显示统计信息"""
    print("\n" + "="*50)
    print("          房源数据分析报告")
    print("="*50)
    
    # 基本统计
    print(f"\n【数据概览】")
    print(f"- 房源总数：{len(df)} 套")
    print(f"- 价格范围：{df['价格'].min()}万 - {df['价格'].max()}万")
    print(f"- 平均价格：{df['价格'].mean():.1f}万")
    print(f"- 平均面积：{df['面积'].mean():.1f}㎡")
    print(f"- 平均单价：{(df['价格'].mean() * 10000 / df['面积'].mean()):.0f}元/㎡")
    
    # 区域分布
    print(f"\n【区域分布】")
    area_counts = df['区域'].value_counts()
    for area, count in area_counts.items():
        avg_price = df[df['区域'] == area]['价格'].mean()
        print(f"- {area}：{count}套，平均价格 {avg_price:.1f}万")
    
    # 工作地点周边房源
    print(f"\n【工作地点周边{WORK_RADIUS}公里房源】")
    nearby_houses = df[df['距离工作地点(km)'] <= WORK_RADIUS]
    print(f"- 数量：{len(nearby_houses)}套")
    if len(nearby_houses) > 0:
        print(f"- 平均价格：{nearby_houses['价格'].mean():.1f}万")
        print(f"\n周边房源列表：")
        nearby_sorted = nearby_houses.sort_values('距离工作地点(km)')
        for _, row in nearby_sorted.iterrows():
            print(f"  - {row['标题']} | {row['区域']}-{row['街道']} | {row['价格']}万 | 距工作地 {row['距离工作地点(km)']}km")
    
    print("\n" + "="*50)

def main():
    """主函数"""
    print("="*50)
    print("      房源地图可视化程序")
    print("="*50)
    
    # 加载数据
    df = load_house_data()
    if df is None:
        return
    
    # 创建地图
    print("\n正在创建地图可视化...")
    m = create_map(df)
    
    # 保存地图
    map_file = save_map(m)
    
    # 显示统计信息
    show_statistics(df)
    
    # 打开地图
    print(f"\n正在打开地图文件...")
    webbrowser.open('file://' + os.path.abspath(map_file))
    
    # 保存更新后的数据
    df.to_csv('房源数据_带距离.csv', index=False, encoding='utf-8-sig')
    print("更新后的数据已保存到 房源数据_带距离.csv")

if __name__ == "__main__":
    main()