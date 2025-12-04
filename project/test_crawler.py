from app.crawler import BaiduNewsCrawler

# 创建爬虫实例
crawler = BaiduNewsCrawler()

# 测试爬虫功能
try:
    keyword = "科技"
    print(f"正在爬取关键词 '{keyword}' 的新闻...")
    result = crawler.crawl(keyword)
    print(f"\n爬取结果：")
    print(f"共获取到 {len(result)} 条新闻")
    print("\n前5条新闻：")
    for i, news in enumerate(result[:5]):
        print(f"\n新闻 {i+1}：")
        print(f"标题：{news.get('title')}")
        print(f"来源：{news.get('source')}")
        print(f"概要：{news.get('summary')}")
        print(f"URL：{news.get('url')}")
        print(f"封面：{news.get('cover')}")
except Exception as e:
    print(f"爬取过程中出错：{e}")
    import traceback
    traceback.print_exc()