from flask import Flask, render_template_string, request, jsonify
import subprocess
import os
import requests

app = Flask(__name__)

# 高德地图API配置
AMAP_API_KEY = "41aeeba9a284f810878d651db436973a"
AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"

# 城市中心坐标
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
}

def geocode(address):
    """使用高德API获取地址的经纬度（仅使用真实数据）"""
    import time
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            params = {'key': AMAP_API_KEY, 'address': address}
            response = requests.get(AMAP_GEOCODE_URL, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('geocodes'):
                location = data['geocodes'][0].get('location', '')
                city = data['geocodes'][0].get('city', '').replace('市', '')
                if location:
                    lng, lat = location.split(',')
                    return float(lat), float(lng), city
            
            print(f"地理编码失败（第{attempt+1}次重试）: {address}")
            time.sleep(1)
            
        except Exception as e:
            print(f"地理编码异常（第{attempt+1}次重试）: {str(e)[:50]}")
            time.sleep(1)
    
    print(f"地理编码彻底失败（已重试{max_retries}次）: {address}")
    return None, None, None

def get_city_by_coordinate(lat, lng):
    """根据坐标判断城市"""
    min_dist = float('inf')
    city = '北京'
    for c, (clat, clng) in CITY_CENTERS.items():
        dist = ((lat-clat)**2 + (lng-clng)**2)**0.5
        if dist < min_dist:
            min_dist = dist
            city = c
    return city

@app.route('/')
def index():
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>房源数据可视化平台</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 600px; margin: 0 auto; background: white; border-radius: 20px; padding: 40px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }
        h1 { text-align: center; color: #333; margin-bottom: 10px; }
        .subtitle { text-align: center; color: #666; margin-bottom: 30px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 8px; color: #333; font-weight: 500; }
        input { width: 100%; padding: 12px 16px; border: 2px solid #e0e0e0; border-radius: 10px; font-size: 16px; transition: all 0.3s; box-sizing: border-box; }
        input:focus { outline: none; border-color: #667eea; }
        button { width: 100%; padding: 14px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; border-radius: 10px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s; }
        button:hover { transform: translateY(-2px); box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4); }
        button:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
        .status { margin-top: 20px; padding: 15px; border-radius: 10px; display: none; }
        .status.success { background: #d4edda; color: #155724; }
        .status.error { background: #f8d7da; color: #721c24; }
        .status.info { background: #d1ecf1; color: #0c5460; }
        .loading { display: inline-block; width: 20px; height: 20px; border: 3px solid #f3f3f3; border-top: 3px solid #667eea; border-radius: 50%; animation: spin 1s linear infinite; }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .result { margin-top: 20px; padding: 20px; background: #f8f9fa; border-radius: 10px; }
        .result h3 { margin-top: 0; }
        .result p { margin: 5px 0; }
        .link-btn { display: inline-block; margin-top: 15px; padding: 10px 20px; background: #667eea; color: white; text-decoration: none; border-radius: 8px; }
        .link-btn:hover { background: #5a6fd6; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏠 房源数据可视化平台</h1>
        <p class="subtitle">输入工作地点，自动爬取周边房源并生成可视化</p>
        
        <div class="form-group">
            <label for="address">📍 工作地点</label>
            <input type="text" id="address" placeholder="请输入详细地址，如：北京市朝阳区望京SOHO" />
        </div>
        
        <div class="form-group">
            <label for="pages">📄 爬取页数（1-10）</label>
            <input type="number" id="pages" value="2" min="1" max="10" />
        </div>
        
        <button id="submit-btn" onclick="startCrawl()">
            <span id="btn-text">🚀 开始爬取并生成可视化</span>
            <span id="btn-loading" class="loading" style="display: none;"></span>
        </button>
        
        <div id="status" class="status"></div>
        
        <div id="result" class="result" style="display: none;">
            <h3>✅ 完成！</h3>
            <p id="result-text"></p>
            <a href="/visualization" target="_blank" class="link-btn">📊 查看可视化页面</a>
        </div>
    </div>

    <script>
        async function startCrawl() {
            const address = document.getElementById('address').value.trim();
            const pages = document.getElementById('pages').value;
            
            if (!address) {
                showStatus('请输入工作地点！', 'error');
                return;
            }
            
            const btn = document.getElementById('submit-btn');
            const btnText = document.getElementById('btn-text');
            const btnLoading = document.getElementById('btn-loading');
            
            btn.disabled = true;
            btnText.style.display = 'none';
            btnLoading.style.display = 'inline-block';
            
            showStatus('正在解析地址...', 'info');
            
            try {
                // 解析地址
                const geoResp = await fetch('/geocode', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ address })
                });
                const geoData = await geoResp.json();
                
                if (!geoData.success) {
                    throw new Error(geoData.message || '地址解析失败');
                }
                
                showStatus(`解析成功！城市：${geoData.city}，坐标：(${geoData.lat.toFixed(4)}, ${geoData.lng.toFixed(4)})`, 'info');
                
                // 爬取数据
                showStatus('正在爬取房源数据...', 'info');
                const crawlResp = await fetch('/crawl', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ city: geoData.city, pages })
                });
                const crawlData = await crawlResp.json();
                
                if (!crawlData.success) {
                    throw new Error(crawlData.message || '爬取失败');
                }
                
                showStatus(`爬取完成！共获取 ${crawlData.count} 条房源数据`, 'info');
                
                // 生成可视化
                showStatus('正在生成可视化页面...', 'info');
                const vizResp = await fetch('/generate-viz', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ city: geoData.city, lat: geoData.lat, lng: geoData.lng })
                });
                const vizData = await vizResp.json();
                
                if (!vizData.success) {
                    throw new Error(vizData.message || '生成失败');
                }
                
                showStatus('完成！', 'success');
                document.getElementById('result-text').innerHTML = 
                    `地址：${address}<br/>城市：${geoData.city}<br/>获取房源：${crawlData.count} 条<br/>文件：${vizData.file}`;
                document.getElementById('result').style.display = 'block';
                
            } catch (error) {
                showStatus('错误：' + error.message, 'error');
            } finally {
                btn.disabled = false;
                btnText.style.display = 'inline';
                btnLoading.style.display = 'none';
            }
        }
        
        function showStatus(message, type) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = 'status ' + type;
            status.style.display = 'block';
        }
    </script>
</body>
</html>
    ''')

@app.route('/visualization')
def visualization():
    # 读取可视化HTML并返回
    viz_file = '可视化_数据版.html'
    if os.path.exists(viz_file):
        with open(viz_file, 'r', encoding='utf-8') as f:
            return f.read()
    return "可视化文件未生成，请先爬取数据"

@app.route('/geocode', methods=['POST'])
def api_geocode():
    address = request.json.get('address', '')
    lat, lng, city = geocode(address)
    if lat:
        return jsonify({'success': True, 'lat': lat, 'lng': lng, 'city': city})
    return jsonify({'success': False, 'message': '无法解析该地址'})

@app.route('/crawl', methods=['POST'])
def api_crawl():
    city = request.json.get('city', '')
    pages = int(request.json.get('pages', '2'))
    
    try:
        result = subprocess.run(
            ['python', 'spider.py', city, str(pages)],
            capture_output=True,
            text=True,
            timeout=300
        )
        if result.returncode == 0:
            # 统计爬取的数量
            csv_file = f'房源数据_{city}.csv'
            if os.path.exists(csv_file):
                import pandas as pd
                df = pd.read_csv(csv_file, encoding='utf-8-sig')
                count = len(df)
            else:
                count = 0
            return jsonify({'success': True, 'count': count})
        else:
            return jsonify({'success': False, 'message': result.stderr})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/generate-viz', methods=['POST'])
def api_generate_viz():
    city = request.json.get('city', '')
    lat = float(request.json.get('lat', 39.9))
    lng = float(request.json.get('lng', 116.4))
    
    try:
        result = subprocess.run(
            ['python', 'generate_visualization.py', city, str(lat), str(lng)],
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            return jsonify({'success': True, 'file': '可视化_数据版.html'})
        else:
            return jsonify({'success': False, 'message': result.stderr})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    print("="*60)
    print("         房源可视化Web服务启动")
    print("="*60)
    print("访问地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务")
    print("="*60)
    app.run(host='0.0.0.0', port=5000, debug=False)