import requests
import json

# 测试数据抓取路由
def test_crawl_data():
    print("测试数据抓取路由...")
    
    url = 'http://127.0.0.1:5000/crawl_data'
    data = {'keyword': '宜宾'}
    
    try:
        # 发送POST请求
        response = requests.post(url, data=data)
        
        print(f"请求状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("请求成功！")
            # 检查响应内容
            if '<title>数据抓取</title>' in response.text:
                print("页面标题正确")
            
            # 查找新闻项目
            if '<div class="news-item">' in response.text:
                print("找到新闻项目")
                # 计算找到的新闻数量
                news_count = response.text.count('<div class="news-item">')
                print(f"共找到 {news_count} 条新闻")
            else:
                print("未找到新闻项目")
                
            # 检查错误信息
            if '<div class="layui-alert layui-alert-danger"' in response.text:
                print("页面包含错误信息")
        else:
            print(f"请求失败: {response.status_code}")
            print(f"响应内容: {response.text[:500]}...")
            
    except Exception as e:
        print(f"测试过程中发生错误: {e}")

if __name__ == "__main__":
    # 首先启动服务器
    import subprocess
    import time
    
    print("正在启动服务器...")
    server_process = subprocess.Popen(
        ["python", "run.py"],
        cwd=".",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # 等待服务器启动
    time.sleep(3)
    
    try:
        # 测试路由
        test_crawl_data()
    finally:
        # 停止服务器
        print("\n正在停止服务器...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()
            print("服务器已强制停止")
