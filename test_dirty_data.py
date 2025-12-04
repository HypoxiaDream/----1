# 测试脏数据过滤功能的脚本
import sys
import os

# 添加项目路径到系统路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'project'))

from app.crawler import BaiduNewsCrawler

def test_dirty_data_filter():
    """测试脏数据过滤功能"""
    print("=== 测试脏数据过滤功能 ===")
    
    # 创建爬虫实例
    crawler = BaiduNewsCrawler()
    
    # 测试1：测试is_valid_news方法
    print("\n1. 测试is_valid_news方法:")
    
    # 测试用例
    test_cases = [
        # (新闻数据, 预期结果, 测试描述)
        ({'title': '正常新闻标题', 'url': 'http://example.com'}, True, '正常新闻'),
        ({'title': '', 'url': 'http://example.com'}, False, '空标题'),
        ({'title': ' ', 'url': 'http://example.com'}, False, '空白标题'),
        ({'title': '无标题新闻', 'url': 'http://example.com'}, False, '包含"无标题"的标题'),
        ({'title': '未知来源新闻', 'url': 'http://example.com'}, False, '包含"未知"的标题'),
        ({'title': '正常标题', 'url': '', 'source': '未知'}, False, '空URL'),
        ({'title': '正常标题', 'url': 'http://example.com', 'source': '未知'}, False, '未知来源'),
        ({'title': '正常标题', 'url': 'http://example.com', 'summary': '这是未知的内容'}, False, '概要包含"未知"'),
        ({'title': '正常标题', 'url': 'http://example.com', 'summary': '这是无标题的内容'}, False, '概要包含"无标题"'),
        ({'title': '正常标题', 'url': 'http://example.com', 'source': '正常来源'}, True, '所有字段正常'),
        ({'title': '正常标题', 'url': 'http://example.com', 'summary': ''}, True, '空概要'),
        ({'title': '正常标题', 'url': 'http://example.com', 'source': ''}, True, '空来源'),
    ]
    
    passed = 0
    total = len(test_cases)
    
    for news_item, expected, description in test_cases:
        result = crawler.is_valid_news(news_item)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {description}: 预期={expected}, 实际={result}")
        if result == expected:
            passed += 1
    
    print(f"\n测试结果: {passed}/{total} 个测试用例通过")
    
    # 测试2：实际抓取测试
    print("\n2. 实际抓取测试:")
    try:
        # 抓取少量数据进行测试
        keyword = "宜宾"
        print(f"正在抓取关键词 '{keyword}' 的新闻数据...")
        news_data = crawler.crawl(keyword)
        
        print(f"\n抓取结果:")
        print(f"  总新闻数: {len(news_data)}")
        
        if news_data:
            print(f"\n前3条新闻:")
            for i, news in enumerate(news_data[:3], 1):
                print(f"\n  新闻 {i}:")
                print(f"    标题: {news['title']}")
                print(f"    来源: {news['source']}")
                print(f"    概要: {news['summary'][:50]}...")
                print(f"    URL: {news['url']}")
                print(f"    封面: {'有' if news['cover'] else '无'}")
    except Exception as e:
        print(f"抓取测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试3：性能测试
    print("\n3. 性能测试:")
    import time
    
    start_time = time.time()
    # 快速测试过滤功能的性能
    test_data = [
        {'title': f'测试标题{i}', 'url': f'http://example.com/{i}', 'source': '测试来源', 'summary': '测试概要'}
        for i in range(1000)
    ]
    
    # 添加一些脏数据
    test_data.extend([
        {'title': '无标题', 'url': 'http://example.com/dirty1', 'source': '未知', 'summary': '脏数据'},
        {'title': '未知内容', 'url': 'http://example.com/dirty2', 'source': '测试来源', 'summary': '未知的内容'},
    ])
    
    filtered_data = [item for item in test_data if crawler.is_valid_news(item)]
    end_time = time.time()
    
    print(f"  测试数据总数: {len(test_data)}")
    print(f"  过滤后数据数: {len(filtered_data)}")
    print(f"  过滤脏数据数: {len(test_data) - len(filtered_data)}")
    print(f"  处理时间: {end_time - start_time:.4f} 秒")
    
    print("\n=== 脏数据过滤功能测试完成 ===")
    return passed == total

def main():
    """主函数"""
    try:
        success = test_dirty_data_filter()
        if success:
            print("\n✅ 所有脏数据过滤功能测试通过！")
            return 0
        else:
            print("\n❌ 部分脏数据过滤功能测试失败！")
            return 1
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())