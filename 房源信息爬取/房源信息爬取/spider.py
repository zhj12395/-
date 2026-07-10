import requests
import pandas as pd
import time
import random
import subprocess
import sys
import os
from bs4 import BeautifulSoup

# 高德地图API配置
AMAP_API_KEY = "41aeeba9a284f810878d651db436973a"
AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"

# 城市中心坐标（用于地理编码失败时的默认值）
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

def get_geocode(address, city):
    """使用高德API获取地址的经纬度（仅使用真实数据）"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            params = {
                'key': AMAP_API_KEY,
                'address': address,
                'city': city
            }
            response = requests.get(AMAP_GEOCODE_URL, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('geocodes'):
                location = data['geocodes'][0].get('location', '')
                if location:
                    lng, lat = location.split(',')
                    return float(lat), float(lng)
            
            print(f"  地理编码失败（第{attempt+1}次重试）: {address}")
            time.sleep(1)
            
        except Exception as e:
            print(f"  地理编码异常（第{attempt+1}次重试）: {str(e)[:50]}")
            time.sleep(1)
    
    # API彻底失败时返回None（不再使用模拟数据）
    print(f"  地理编码失败（已重试{max_retries}次）: {address}")
    return None, None

# 尝试导入 fake-useragent，如果没有则使用默认UA
try:
    from fake_useragent import UserAgent
    ua = UserAgent()
    HAS_FAKE_UA = True
except ImportError:
    HAS_FAKE_UA = False
    print("提示: 安装 fake-useragent 可获得更好的反爬效果: pip install fake-useragent")

# 配置参数
CITY_CODES = {
    '北京': 'beijing',
    '上海': 'shanghai',
    '深圳': 'shenzhen',
    '广州': 'guangzhou',
    '成都': 'chengdu',
    '杭州': 'hangzhou',
    '武汉': 'wuhan',
    '西安': 'xian',
    '重庆': 'chongqing',
    '南京': 'nanjing',
    '天津': 'tianjin',
    '苏州': 'suzhou',
    '郑州': 'zhengzhou',
    '长沙': 'changsha',
    '东莞': 'dongguan',
    '青岛': 'qingdao',
    '沈阳': 'shenyang',
    '宁波': 'ningbo',
    '昆明': 'kunming',
    '大连': 'dalian'
}

BASE_URL_TEMPLATE = "https://{city}.anjuke.com/sale/"

# 代理池（可选，填入有效代理）
PROXIES_POOL = [
    # {"http": "http://ip:port", "https": "http://ip:port"},
    # {"http": "http://ip:port", "https": "http://ip:port"},
]

# 延时配置（秒）
DELAY_CONFIG = {
    'min_delay': 5,        # 最小延时
    'max_delay': 15,       # 最大延时
    'page_delay': 8,       # 翻页延时基数
    'cooldown': 60,        # 被拦截后的冷却时间
    'city_switch': 15,     # 切换城市延时
}

# 常用浏览器UA列表（备用）
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
]

def get_random_ua():
    """获取随机User-Agent"""
    if HAS_FAKE_UA:
        try:
            return ua.random
        except:
            pass
    return random.choice(USER_AGENTS)

def get_random_proxy():
    """获取随机代理"""
    if not PROXIES_POOL:
        return None
    return random.choice(PROXIES_POOL)

def get_headers(city_code='beijing'):
    """生成随机请求头"""
    ua_str = get_random_ua()
    return {
        'User-Agent': ua_str,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': f'https://{city_code}.anjuke.com/',
        'Connection': 'keep-alive',
        'Cache-Control': 'max-age=0',
        'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1',
        'Upgrade-Insecure-Requests': '1',
    }

def build_url(city_code, page=1):
    """构建目标URL"""
    if page == 1:
        return BASE_URL_TEMPLATE.format(city=city_code)
    else:
        return BASE_URL_TEMPLATE.format(city=city_code) + f"p{page}/"

def check_blocked(html):
    """检测是否被反爬拦截"""
    if not html:
        return True
    blocked_keywords = [
        '访问过于频繁',
        '访问频率过高',
        '请输入验证码',
        '安全验证',
        '人机验证',
        '访问被拒绝',
        '请求过于频繁',
        '暂时无法访问',
        '系统繁忙',
        '请稍后再试',
    ]
    for keyword in blocked_keywords:
        if keyword in html:
            return True
    return False

def fetch_page(url, city_code='beijing'):
    """获取网页内容，增强反爬机制"""
    max_retries = 5
    base_retry_delay = 10
    
    for attempt in range(max_retries):
        try:
            # 随机延时，模拟人类访问
            delay = random.uniform(DELAY_CONFIG['min_delay'], DELAY_CONFIG['max_delay'])
            print(f"  等待 {delay:.1f} 秒...")
            time.sleep(delay)
            
            # 创建会话，保持连接
            session = requests.Session()
            headers = get_headers(city_code)
            session.headers.update(headers)
            
            # 获取代理（如果配置了）
            proxies = get_random_proxy()
            
            # 先访问主页获取Cookie
            main_url = f'https://{city_code}.anjuke.com/'
            print(f"  访问主页: {main_url}")
            session.get(main_url, timeout=30, proxies=proxies)
            
            # 随机延时后访问目标页面
            time.sleep(random.uniform(1, 3))
            
            # 访问目标页面
            print(f"  访问目标: {url}")
            response = session.get(url, timeout=30, proxies=proxies)
            
            # 检查是否被拦截
            if check_blocked(response.text):
                print(f"  !! 检测到反爬拦截，触发冷却机制...")
                cooldown = DELAY_CONFIG['cooldown'] + random.uniform(0, 20)
                print(f"  冷却等待 {cooldown:.0f} 秒后重试...")
                time.sleep(cooldown)
                
                if attempt < max_retries - 1:
                    continue
                else:
                    return None
            
            if response.status_code == 200:
                print(f"  OK 第{attempt+1}次请求成功")
                return response.text
            else:
                print(f"  XX 第{attempt+1}次请求失败，状态码: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"  XX 第{attempt+1}次请求失败: {str(e)[:100]}")
            
            if attempt < max_retries - 1:
                retry_delay = base_retry_delay * (attempt + 1) + random.uniform(0, 10)
                print(f"  将在 {retry_delay:.0f} 秒后重试...")
                time.sleep(retry_delay)
    
    print(f"\n  XXX 已尝试 {max_retries} 次，均失败")
    return None

def parse_houses(html, city='北京'):
    """解析安居客网页中的房源信息"""
    houses = []
    if not html:
        return houses
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # 查找房源列表（使用正确的标签）
    house_list = soup.find_all('div', class_='property')
    print(f"发现 {len(house_list)} 个房源项")
    
    if not house_list:
        print("警告：未找到房源列表，可能网站结构已变化")
        return houses
    
    for idx, house in enumerate(house_list):
        try:
            # 获取标题
            title_tag = house.find('h3', class_='property-content-title-name')
            title = title_tag.get_text(strip=True) if title_tag else '未知'
            
            # 获取价格
            price_tag = house.find('span', class_='property-price-total-num')
            price_text = price_tag.get_text(strip=True) if price_tag else '0'
            
            # 解析价格
            price = 0
            try:
                price = float(price_text.replace(',', '').strip())
            except:
                price = 0
            
            # 获取所有信息文本
            info_texts = house.find_all('p', class_='property-content-info-text')
            
            area = 0
            layout = '未知'
            orientation = '未知'
            floor = '未知'
            
            for text_tag in info_texts:
                text = text_tag.get_text(strip=True)
                if '㎡' in text:
                    try:
                        area = float(text.replace('㎡', '').replace(',', '').strip())
                    except:
                        area = 0
                elif '室' in text and '厅' in text:
                    layout = text
                elif '南' in text or '北' in text or '东' in text or '西' in text:
                    if orientation == '未知':
                        orientation = text
                elif '层' in text:
                    floor = text
            
            # 获取小区名称和位置
            comm_name_tag = house.find('p', class_='property-content-info-comm-name')
            comm_name = comm_name_tag.get_text(strip=True) if comm_name_tag else '未知'
            
            comm_address_tag = house.find('p', class_='property-content-info-comm-address')
            region = '未知'
            street = '未知'
            
            if comm_address_tag:
                spans = comm_address_tag.find_all('span')
                if len(spans) >= 2:
                    region = spans[0].get_text(strip=True)
                    street = spans[1].get_text(strip=True)
            
            # 获取标签信息（装修等）
            tags = house.find_all('span', class_='property-content-info-tag')
            decoration = '未知'
            
            for tag in tags:
                tag_text = tag.get_text(strip=True)
                if '装修' in tag_text:
                    decoration = tag_text
                    break
            
            # 只有价格和面积有效且能获取真实坐标才添加
            if price > 0 and area > 0:
                # 使用地理编码API获取真实坐标
                address = f"{city}{region}{street}{comm_name}"
                lat, lng = get_geocode(address, city)
                
                # 地理编码失败时，尝试只用小区名
                if lat is None or lng is None:
                    address2 = f"{city}{comm_name}"
                    lat, lng = get_geocode(address2, city)
                
                # 地理编码API调用延时（避免频率限制）
                time.sleep(0.1)
                
                # 只有获取到真实坐标才保存
                if lat is not None and lng is not None:
                    houses.append({
                        "标题": title,
                        "价格": price,
                        "面积": area,
                        "户型": layout,
                        "区域": region,
                        "街道": street,
                        "小区": comm_name,
                        "latitude": lat,
                        "longitude": lng,
                        "朝向": orientation,
                        "楼层": floor,
                        "装修": decoration,
                        "城市": city
                    })
                    print(f"OK 解析房源 {idx+1}: {title[:20]}... 价格:{price}万 面积:{area}平 坐标:{lat:.6f},{lng:.6f}")
                else:
                    print(f"XX 跳过无坐标房源 {idx+1}: {title[:30]}...")
            else:
                print(f"XX 跳过无效房源 {idx+1}: 价格={price}万 面积={area}平")
                
        except Exception as e:
            print(f"XX 解析房源 {idx+1} 失败: {str(e)[:100]}")
            continue
    
    return houses

def save_to_csv(houses, filename='房源数据.csv'):
    """保存数据到CSV文件"""
    df = pd.DataFrame(houses)
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"\nOK 数据已保存到 {filename}")
    return df

def update_all_data_files(all_houses):
    """更新所有房源数据文件"""
    print("\n" + "="*60)
    print("           更新所有数据文件")
    print("="*60)
    
    # 创建全量DataFrame
    df_new = pd.DataFrame(all_houses)
    
    # 1. 更新/追加到所有房源数据.csv
    all_data_file = '所有房源数据.csv'
    if os.path.exists(all_data_file):
        df_existing = pd.read_csv(all_data_file, encoding='utf-8-sig')
        # 合并数据（根据标题去重，新数据优先）
        df_combined = pd.concat([df_new, df_existing]).drop_duplicates(subset=['标题', '城市'], keep='first')
        df_combined = df_combined.reset_index(drop=True)
        df_combined.to_csv(all_data_file, index=False, encoding='utf-8-sig')
        print(f"OK 已更新 {all_data_file} (共 {len(df_combined)} 条)")
    else:
        df_new.to_csv(all_data_file, index=False, encoding='utf-8-sig')
        print(f"OK 已创建 {all_data_file} (共 {len(df_new)} 条)")
    
    # 2. 生成所有房源数据.txt报告
    txt_file = '所有房源数据.txt'
    report = []
    report.append("="*70)
    report.append("                     房源信息汇总报告")
    report.append("="*70)
    report.append(f"生成时间：{pd.Timestamp.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
    report.append(f"数据总量：{len(df_combined)} 条")
    
    # 获取所有城市
    cities = df_combined['城市'].unique() if '城市' in df_combined.columns else ['北京']
    report.append(f"涉及城市：{', '.join(cities)}")
    report.append("")
    
    # 总体统计
    report.append("【总体统计】")
    report.append(f"  • 房源总数：{len(df_combined)} 套")
    report.append(f"  • 价格范围：{df_combined['价格'].min()}万 - {df_combined['价格'].max()}万")
    report.append(f"  • 平均价格：{df_combined['价格'].mean():.1f}万")
    report.append(f"  • 平均面积：{df_combined['面积'].mean():.1f}㎡")
    if len(df_combined) > 0:
        report.append(f"  • 平均单价：{(df_combined['价格'].mean() * 10000 / df_combined['面积'].mean()):.0f}元/㎡")
    report.append("")
    
    # 按城市统计
    if '城市' in df_combined.columns:
        report.append("【城市分布】")
        for city in cities:
            city_data = df_combined[df_combined['城市'] == city]
            report.append(f"  • {city}：{len(city_data)}套，均价 {city_data['价格'].mean():.1f}万")
        report.append("")
    
    # 按区域统计（取前15）
    if '区域' in df_combined.columns:
        report.append("【区域分布 Top15】")
        area_counts = df_combined['区域'].value_counts().head(15)
        for area, count in area_counts.items():
            avg_price = df_combined[df_combined['区域'] == area]['价格'].mean()
            report.append(f"  • {area}：{count}套，均价 {avg_price:.1f}万")
        report.append("")
    
    # 户型分布
    if '户型' in df_combined.columns:
        report.append("【户型分布】")
        layout_counts = df_combined['户型'].value_counts().head(10)
        for layout, count in layout_counts.items():
            avg_price = df_combined[df_combined['户型'] == layout]['价格'].mean()
            report.append(f"  • {layout}：{count}套，均价 {avg_price:.1f}万")
        report.append("")
    
    # 价格区间分布
    report.append("【价格区间分布】")
    bins = [0, 200, 300, 400, 500, 800, float('inf')]
    labels = ['200万以下', '200-300万', '300-400万', '400-500万', '500-800万', '800万以上']
    df_combined['价格区间'] = pd.cut(df_combined['价格'], bins=bins, labels=labels)
    price_counts = df_combined['价格区间'].value_counts().sort_index()
    for interval, count in price_counts.items():
        percentage = (count / len(df_combined)) * 100
        report.append(f"  • {interval}：{count}套（占比 {percentage:.1f}%）")
    report.append("")
    
    # 所有房源列表
    report.append("【房源明细】")
    report.append("-"*70)
    for idx, row in df_combined.iterrows():
        report.append(f"{idx+1}. {row.get('标题', '未知')[:50]}")
        report.append(f"   价格：{row.get('价格', 0)}万 | 面积：{row.get('面积', 0)}㎡ | {row.get('户型', '未知')}")
        report.append(f"   位置：{row.get('城市', '')} {row.get('区域', '')} {row.get('街道', '')}")
        report.append(f"   小区：{row.get('小区', '未知')} | 朝向：{row.get('朝向', '未知')} | 楼层：{row.get('楼层', '未知')}")
        report.append("")
    
    # 保存TXT
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    print(f"OK 已生成 {txt_file}")
    
    return df_combined

def get_user_inputs():
    """获取用户输入参数"""
    # 城市选择
    print("\n" + "="*60)
    print("           请选择要爬取的城市")
    print("="*60)
    print("支持的城市：")
    for i, city in enumerate(CITY_CODES.keys(), 1):
        print(f"  {i:2}. {city}")
    print("="*60)
    
    while True:
        city_input = input("\n请输入城市名称或序号（多个城市用逗号分隔，直接回车默认北京）: ").strip()
        if not city_input:
            selected_cities = ['北京']
            break
        
        selected_cities = []
        invalid = False
        
        for part in city_input.replace('，', ',').split(','):
            part = part.strip()
            if not part:
                continue
            # 检查是否是数字序号
            if part.isdigit():
                idx = int(part) - 1
                if 0 <= idx < len(CITY_CODES):
                    selected_cities.append(list(CITY_CODES.keys())[idx])
                else:
                    print(f"  序号 {part} 无效")
                    invalid = True
            elif part in CITY_CODES:
                selected_cities.append(part)
            else:
                print(f"  城市 '{part}' 不在支持列表中")
                invalid = True
        
        if not invalid and selected_cities:
            break
    
    # 页数选择
    print("\n" + "-"*60)
    print("请输入要爬取的页数（每页约30条房源，直接回车默认1页）:")
    while True:
        pages_input = input("页数: ").strip()
        if not pages_input:
            max_pages = 1
            break
        if pages_input.isdigit() and int(pages_input) > 0:
            max_pages = min(int(pages_input), 50)  # 最多50页，防止过度爬取
            break
        print("请输入有效的正整数")
    
    return selected_cities, max_pages

def crawl_city(city_name, city_code, max_pages, all_houses):
    """爬取单个城市的数据"""
    print("\n" + "="*60)
    print(f"           正在爬取 {city_name} 的房源数据")
    print("="*60)
    print(f"目标页数: {max_pages} 页")
    print(f"延时配置: {DELAY_CONFIG['min_delay']}-{DELAY_CONFIG['max_delay']}秒/请求")
    print("-"*60)
    
    consecutive_empty = 0  # 连续空页计数
    
    for page in range(1, max_pages + 1):
        print(f"\n>>> 正在获取 {city_name} 第 {page} 页...")
        url = build_url(city_code, page)
        print(f"URL: {url}")
        
        html = fetch_page(url, city_code)
        
        if not html:
            print(f"XX {city_name} 第 {page} 页爬取失败，跳过")
            consecutive_empty += 1
            if consecutive_empty >= 2:
                print(f"  连续 {consecutive_empty} 页失败，停止 {city_name} 的爬取")
                break
            continue
        
        # 解析数据
        houses = parse_houses(html, city_name)
        
        if houses:
            all_houses.extend(houses)
            print(f"OK {city_name} 第 {page} 页: 获取 {len(houses)} 条数据")
            consecutive_empty = 0  # 重置计数
        else:
            print(f"XX {city_name} 第 {page} 页: 未解析到数据")
            consecutive_empty += 1
            if consecutive_empty >= 3:
                print(f"  连续 3 页无数据，停止 {city_name} 的爬取")
                break
        
        # 翻页间隔（更长的随机延时）
        if page < max_pages:
            interval = DELAY_CONFIG['page_delay'] + random.uniform(0, 10)
            print(f"  翻页等待 {interval:.1f} 秒...")
            time.sleep(interval)
    
    return all_houses

def main():
    """主函数，支持命令行参数"""
    print("="*60)
    print("           房源信息爬取程序（多城市多页版）")
    print("="*60)
    
    # 支持命令行参数：python spider.py 城市 页数
    if len(sys.argv) >= 3:
        city_input = sys.argv[1]
        pages_input = sys.argv[2]
        
        # 解析城市
        selected_cities = []
        for part in city_input.replace('，', ',').split(','):
            part = part.strip()
            if part in CITY_CODES:
                selected_cities.append(part)
            elif part.isdigit():
                idx = int(part) - 1
                if 0 <= idx < len(CITY_CODES):
                    selected_cities.append(list(CITY_CODES.keys())[idx])
        
        # 解析页数
        if pages_input.isdigit() and int(pages_input) > 0:
            max_pages = min(int(pages_input), 50)
        else:
            max_pages = 1
        
        if not selected_cities:
            selected_cities = ['北京']
        
        print(f"命令行模式：城市={selected_cities}, 页数={max_pages}")
    else:
        # 交互式模式
        selected_cities, max_pages = get_user_inputs()
    
    all_houses = []
    
    # 爬取每个城市的数据
    for city_name in selected_cities:
        city_code = CITY_CODES[city_name]
        all_houses = crawl_city(city_name, city_code, max_pages, all_houses)
        
        # 城市间隔
        if len(selected_cities) > 1 and city_name != selected_cities[-1]:
            interval = DELAY_CONFIG['city_switch'] + random.uniform(0, 15)
            print(f"\n切换城市前等待 {interval:.1f} 秒...")
            time.sleep(interval)
    
    if not all_houses:
        print("\nXXX 未能获取到任何房源数据！")
        print("可能原因：")
        print("  1. 网站访问被限制（反爬机制）")
        print("  2. 网络连接问题")
        print("  3. 网站结构已变更")
        print("\n解决建议：")
        print("  1. 稍后重试")
        print("  2. 在浏览器中访问网站确认可访问性")
        print("  3. 如需绕过反爬，请手动获取Cookie并填入脚本")
        print("  4. 考虑使用代理IP")
        return None
    
    # 保存本次爬取的数据
    city_str = "_".join(selected_cities)
    filename = f'房源数据_{city_str}.csv'
    df = save_to_csv(all_houses, filename)
    
    # 更新所有数据文件（CSV、TXT、可视化）
    df_all = update_all_data_files(all_houses)
    
    # 为每个城市生成可视化页面
    print("\n" + "="*60)
    print("           生成可视化网页")
    print("="*60)
    
    # 获取本次爬取涉及的城市
    cities = df_all['城市'].unique() if '城市' in df_all.columns else []
    
    for city in cities:
        print(f"\n正在生成 {city} 的可视化页面...")
        try:
            result = subprocess.run(
                [sys.executable, 'generate_visualization.py', city],
                capture_output=True,
                text=True,
                timeout=60
            )
            if result.returncode == 0:
                print(f"OK {city} 可视化页面生成成功")
            else:
                print(f"XX {city} 可视化生成失败: {result.stderr}")
        except Exception as e:
            print(f"XX {city} 生成出错: {str(e)}")
    
    # 打印本次生成的文件列表
    print("\n" + "="*60)
    print("           已生成的可视化文件")
    print("="*60)
    for city in cities:
        html_files = [f for f in os.listdir('.') if f.startswith(f'可视化_{city}_') and f.endswith('.html')]
        if html_files:
            html_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            print(f"  - {html_files[0]}")
    
    # 打印数据预览
    print("\n" + "="*60)
    print("           数据统计")
    print("="*60)
    print(f"本次爬取: {len(all_houses)} 条")
    print(f"累计总量: {len(df_all)} 条")
    print(f"涉及城市: {len(df_all['城市'].unique()) if '城市' in df_all.columns else 1} 个")
    print("\n各城市数据量：")
    for city in df_all['城市'].unique():
        count = len(df_all[df_all['城市'] == city])
        print(f"  {city}: {count} 条")
    
    print("\n数据预览：")
    print("-"*60)
    print(df_all[['城市', '标题', '价格', '面积', '户型', '区域']].head(10))
    print("-"*60)
    
    print("\n" + "="*60)
    print("           已生成的文件")
    print("="*60)
    print("  - 所有房源数据.csv - 累计全量数据")
    print("  - 所有房源数据.txt - 数据汇总报告")
    print("  - 可视化_数据版.html - 交互式可视化网页")
    print("="*60)
    
    return df_all

if __name__ == "__main__":
    main()