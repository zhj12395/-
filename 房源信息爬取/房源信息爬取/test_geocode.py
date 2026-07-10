import requests

AMAP_API_KEY = '41aeeba9a284f810878d651db436973a'
url = 'https://restapi.amap.com/v3/geocode/geo'

# 测试上海地址
params = {
    'key': AMAP_API_KEY,
    'address': '上海浦东三林招商臻境',
    'city': '上海'
}
response = requests.get(url, params=params, timeout=5)
data = response.json()
print('测试上海地址:')
print('状态:', data.get('status'))
if data.get('geocodes'):
    loc = data['geocodes'][0].get('location', '')
    print('坐标:', loc)
    if loc:
        lng, lat = loc.split(',')
        print('经度:', lng)
        print('纬度:', lat)
else:
    print('返回:', data)