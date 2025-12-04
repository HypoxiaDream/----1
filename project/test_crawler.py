#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试数据抓取功能
"""

from app.crawler import BaiduNewsCrawler

if __name__ == "__main__":
    print("开始测试数据抓取功能...")
    
    # 测试爬虫类
    crawler = BaiduNewsCrawler()
    
    # 测试抓取功能
    keyword = "宜宾"
    print(f"\n测试抓取关键词：{keyword}")
    
    try:
        results = crawler.crawl(keyword)
        print(f"抓取成功，共获取 {len(results)} 条新闻")
        
        if results:
            print("\n部分抓取结果：")
            for i, item in enumerate(results[:3], 1):
                print(f"\n新闻 {i}:")
                print(f"标题: {item['标题']}")
                print(f"概要: {item['概要']}")
                print(f"来源: {item['来源']}")
                print(f"原始URL: {item['原始URL']}")
                print(f"封面: {item['封面']}")
    except Exception as e:
        print(f"抓取失败，错误信息：{e}")
    
    print("\n测试结束")