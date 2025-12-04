from app.crawler import BaiduNewsCrawler

def test_crawler():
    print("测试百度新闻爬虫...")
    
    # 创建爬虫实例
    crawler = BaiduNewsCrawler()
    
    # 测试抓取关键词
    keyword = "宜宾"
    print(f"\n正在抓取关键词 '{keyword}' 的新闻...")
    
    # 执行抓取
    news_list = crawler.crawl(keyword)
    
    # 输出结果
    print(f"\n抓取完成！共获取到 {len(news_list)} 条新闻：")
    print("=" * 50)
    
    for i, news in enumerate(news_list, 1):
        print(f"\n新闻 {i}:")
        print(f"标题: {news['title']}")
        print(f"来源: {news['source']}")
        print(f"URL: {news['url']}")
        print(f"摘要: {news['summary'][:100]}...")
        print(f"封面: {news['cover']}")
        print("-" * 50)
    
    if len(news_list) > 0:
        print("\n✓ 爬虫测试成功！")
    else:
        print("\n✗ 爬虫测试失败，未获取到新闻！")

if __name__ == "__main__":
    test_crawler()
