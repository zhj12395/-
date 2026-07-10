import pandas as pd
import os
import sys
import requests
from datetime import datetime

# 高德地图API配置
AMAP_API_KEY = "41aeeba9a284f810878d651db436973a"
AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"

# 城市中心坐标映射
CITY_CENTERS = {
    '北京': (39.9042, 116.4074),
    '上海': (31.2304, 121.4737),
    '深圳': (22.5431, 114.0579),
    '广州': (23.1291, 113.2644),
    '成都': (30.5728, 104.0668),
    '杭州': (30.2741, 120.1551),
    '武汉': (30.5928, 114.3055),
    '西安': (34.3416, 108.9398),
    '重庆': (29.4316, 106.9123),
    '南京': (32.0603, 118.7969),
    '天津': (39.3434, 117.3616),
    '苏州': (31.2989, 120.5853),
    '郑州': (34.7466, 113.6253),
    '长沙': (28.2282, 112.9388),
    '东莞': (23.0205, 113.7518),
    '青岛': (36.0671, 120.3826),
    '沈阳': (41.8057, 123.4328),
    '宁波': (29.8683, 121.5440),
    '昆明': (25.0406, 102.7129),
    '大连': (38.9140, 121.6147)
}

def geocode(address):
    """使用高德API获取地址的经纬度"""
    try:
        params = {
            'key': AMAP_API_KEY,
            'address': address
        }
        response = requests.get(AMAP_GEOCODE_URL, params=params, timeout=10)
        data = response.json()
        
        if data.get('status') == '1' and data.get('geocodes'):
            location = data['geocodes'][0].get('location', '')
            formatted_address = data['geocodes'][0].get('formatted_address', '')
            city = data['geocodes'][0].get('city', '')
            if location:
                lng, lat = location.split(',')
                return float(lat), float(lng), city, formatted_address
    except Exception as e:
        print(f"地理编码失败: {str(e)[:50]}")
    
    return None, None, None, None

def get_city_by_coordinate(lat, lng):
    """根据坐标判断所属城市"""
    min_distance = float('inf')
    matched_city = '北京'
    
    for city, (city_lat, city_lng) in CITY_CENTERS.items():
        distance = ((lat - city_lat) ** 2 + (lng - city_lng) ** 2) ** 0.5
        if distance < min_distance:
            min_distance = distance
            matched_city = city
    
    return matched_city

def generate_html_for_city(city_name, work_lat, work_lng):
    """为指定城市生成可视化HTML，数据直接嵌入"""
    
    # 读取该城市的数据文件
    csv_file = f'房源数据_{city_name}.csv'
    
    if not os.path.exists(csv_file):
        print(f"错误：未找到 {csv_file}")
        return False
    
    df = pd.read_csv(csv_file, encoding='utf-8-sig')
    print(f"读取 {csv_file}，共 {len(df)} 条数据")
    print(f"工作地点坐标: ({work_lat}, {work_lng})")
    
    # 转换为JavaScript数组格式
    data_rows = []
    for _, row in df.iterrows():
        lat = float(row.get('latitude', work_lat))
        lng = float(row.get('longitude', work_lng))
        
        data_rows.append(f'''{{
            title: "{str(row.get('标题', '')).replace('"', '\\"').replace("'", "\\'")}",
            price: {row.get('价格', 0)},
            area: {row.get('面积', 0)},
            layout: "{str(row.get('户型', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            district: "{str(row.get('区域', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            street: "{str(row.get('街道', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            community: "{str(row.get('小区', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            lat: {lat},
            lng: {lng},
            orientation: "{str(row.get('朝向', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            floor: "{str(row.get('楼层', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            decoration: "{str(row.get('装修', '未知')).replace('"', '\\"').replace("'", "\\'")}",
            city: "{str(row.get('城市', city_name)).replace('"', '\\"').replace("'", "\\'")}"
        }}''')
    
    data_js = '[\n' + ',\n'.join(data_rows) + '\n]'
    
    # 读取高德地图模板
    template_file = '可视化_高德模板.html'
    if not os.path.exists(template_file):
        print(f"错误：未找到模板文件 {template_file}")
        return False
    
    with open(template_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # 替换数据占位符
    html_content = html_content.replace('DATA_PLACEHOLDER', data_js)
    html_content = html_content.replace('WORK_LAT', str(work_lat))
    html_content = html_content.replace('WORK_LNG', str(work_lng))
    
    # 生成带城市名和时间戳的文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'可视化_{city_name}_{timestamp}.html'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # 同时更新主文件
    main_file = '可视化_数据版.html'
    with open(main_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"已生成: {output_file}")
    print(f"已更新: {main_file}")
    return True

def main():
    """主函数：支持命令行参数或交互式输入"""
    
    if len(sys.argv) == 1:
        # 交互式模式
        print("="*60)
        print("         房源可视化生成器")
        print("="*60)
        
        # 输入工作地点
        address = input("请输入你的工作地点（如：北京市朝阳区望京SOHO）：").strip()
        if not address:
            print("错误：工作地点不能为空")
            return
        
        # 地理编码
        print(f"\n正在解析地址: {address}")
        lat, lng, city, formatted_addr = geocode(address)
        
        if lat is None:
            print("错误：无法解析该地址")
            return
        
        print(f"解析成功！")
        print(f"完整地址: {formatted_addr}")
        print(f"坐标: ({lat:.6f}, {lng:.6f})")
        
        # 判断城市
        if not city:
            city = get_city_by_coordinate(lat, lng)
        print(f"所属城市: {city}")
        
        # 爬取数据
        print(f"\n正在爬取 {city} 的房源数据...")
        import subprocess
        result = subprocess.run(
            [sys.executable, 'spider.py', city, '2'],
            capture_output=True,
            text=True,
            timeout=300
        )
        if result.returncode == 0:
            print("爬取成功！")
            # 生成可视化
            generate_html_for_city(city, lat, lng)
            print("\n可视化页面已生成，可直接打开 可视化_数据版.html")
        else:
            print(f"爬取失败: {result.stderr}")
    
    elif len(sys.argv) >= 3:
        # 命令行模式: python generate_visualization.py 城市名 纬度 经度
        city = sys.argv[1]
        work_lat = float(sys.argv[2])
        work_lng = float(sys.argv[3])
        generate_html_for_city(city, work_lat, work_lng)
    
    else:
        print("用法:")
        print("  python generate_visualization.py          # 交互式模式")
        print("  python generate_visualization.py 城市 纬度 经度   # 命令行模式")

if __name__ == "__main__":
    main()