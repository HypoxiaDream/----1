import requests
import json

# 测试API路由
def test_api_crawl():
    print("测试API路由 /api/crawl...")
    
    # 设置请求URL
    url = "http://127.0.0.1:5000/api/crawl"
    
    # 设置请求头
    headers = {
        "Content-Type": "application/json"
    }
    
    # 设置请求数据
    payload = {
        "keyword": "宜宾"
    }
    
    try:
        # 发送POST请求
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        
        # 检查响应状态码
        if response.status_code == 200:
            # 解析响应数据
            result = response.json()
            print(f"API请求成功，状态码: {response.status_code}")
            print(f"返回消息: {result.get('message')}")
            print(f"获取到新闻数量: {len(result.get('data', []))}")
            
            # 打印前两条新闻
            if result.get('data'):
                print("\n前两条新闻示例:")
                for i, news in enumerate(result['data'][:2], 1):
                    print(f"\n新闻 {i}:")
                    print(f"标题: {news.get('title')}")
                    print(f"来源: {news.get('source')}")
                    print(f"URL: {news.get('url')}")
            return True
        else:
            print(f"API请求失败，状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
    except requests.exceptions.ConnectionError as e:
        print(f"无法连接到服务器: {e}")
        print("请确保Flask服务器正在运行。")
        return False
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        return False

# 测试HTML页面表单提交
def test_html_form():
    print("\n测试HTML表单提交 /crawl_data...")
    
    # 设置请求URL
    url = "http://127.0.0.1:5000/crawl_data"
    
    # 设置请求数据
    payload = {
        "keyword": "宜宾"
    }
    
    try:
        # 发送POST请求
        response = requests.post(url, data=payload)
        
        # 检查响应状态码
        if response.status_code == 200:
            print(f"HTML表单提交成功，状态码: {response.status_code}")
            print("页面内容长度: {len(response.text)} 字符")
            
            # 检查是否包含"已获取到"关键字
            if "已获取到" in response.text:
                print("页面包含数据抓取结果")
                return True
            else:
                print("页面可能未包含数据抓取结果")
                return False
        else:
            print(f"HTML表单提交失败，状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
    except requests.exceptions.ConnectionError as e:
        print(f"无法连接到服务器: {e}")
        print("请确保Flask服务器正在运行。")
        return False
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    print("=== 测试数据抓取功能 ===")
    
    # 先启动服务器（在另一个终端中）
    print("请确保Flask服务器已经启动。")
    print("如果服务器未启动，请在另一个终端中运行: python run.py")
    input("按回车键继续测试...")
    
    # 测试API路由
    api_success = test_api_crawl()
    
    # 测试HTML表单
    html_success = test_html_form()
    
    print("\n=== 测试结果 ===")
    print(f"API路由测试: {'通过' if api_success else '失败'}")
    print(f"HTML表单测试: {'通过' if html_success else '失败'}")
    
    if api_success and html_success:
        print("\n✅ 所有测试通过！数据抓取功能正常工作。")
    else:
        print("\n❌ 部分测试失败，请检查问题。")
