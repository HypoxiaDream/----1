import requests
import json

# 测试数据
items = [1]  # 假设ID为1的记录存在于数据库中

# 构造请求
url = 'http://localhost:5000/api/save-crawled-items'
headers = {
    'Content-Type': 'application/json'
}

try:
    # 发送请求
    response = requests.post(url, headers=headers, data=json.dumps({'items': items}))
    
    # 打印响应
    print(f'状态码: {response.status_code}')
    print(f'响应内容: {response.text}')
    
    # 解析响应
    data = response.json()
    print(f'存储成功的数量: {data.get("saved_count", 0)}')
    
except Exception as e:
    print(f'请求失败: {str(e)}')
