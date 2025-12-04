import requests
from bs4 import BeautifulSoup
import re

class BaiduNewsCrawler:
    """
    百度新闻数据抓取模块
    用于从百度新闻接口获取指定关键字的新闻数据
    """
    
    def __init__(self):
        # 设置请求头，模拟浏览器访问
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.97 Safari/537.36 Core/1.116.586.400 QQBrowser/19.8.6883.400',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9,en-GB;q=0.8,zh-CN;q=0.7,zh;q=0.6',
            'Cache-Control': 'max-age=0',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # 百度新闻搜索接口URL模板
        self.base_url = 'https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={keyword}'
    
    def is_valid_news(self, news_item):
        """
        检查新闻数据是否有效，过滤脏数据
        
        Args:
            news_item (dict): 新闻数据字典
            
        Returns:
            bool: True表示有效数据，False表示脏数据
        """
        # 定义脏数据关键词列表
        dirty_keywords = ['未知', '无标题', 'null', 'None']
        
        # 检查标题
        if not news_item.get('title'):
            return False
        
        title = news_item['title'].strip()
        if not title:
            return False
        
        # 检查标题是否包含脏数据关键词
        for keyword in dirty_keywords:
            if keyword in title:
                return False
        
        # 检查来源
        source = news_item.get('source', '').strip()
        if source and source in dirty_keywords:
            return False
        
        # 检查概要
        summary = news_item.get('summary', '').strip()
        if summary and any(keyword in summary for keyword in dirty_keywords):
            return False
        
        # 检查URL
        if not news_item.get('url'):
            return False
        
        return True
    
    def crawl(self, keyword):
        """
        根据关键字抓取百度新闻数据
        
        Args:
            keyword (str): 搜索关键字
            
        Returns:
            list: 新闻数据列表，每个元素为包含标题、概要、封面、原始URL和来源的字典
        """
        try:
            # 构造完整的URL
            url = self.base_url.format(keyword=keyword)
            
            # 发送HTTP请求
            response = requests.get(url, headers=self.headers)
            response.encoding = 'utf-8'
            
            # 检查请求是否成功
            if response.status_code != 200:
                print(f"请求失败，状态码：{response.status_code}")
                return []
            
            # 解析HTML内容
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 添加调试信息：保存HTML内容到文件
            with open('baidu_news.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("HTML内容已保存到baidu_news.html文件")
            
            # 查找新闻列表 - 使用正确的选择器
            news_items = soup.select('.result-op.c-container.xpath-log.new-pmd')
            print(f"找到 {len(news_items)} 个新闻项")
            
            # 存储提取的新闻数据
            news_data = []
            
            for item in news_items:
                try:
                    # 提取标题和URL
                    title_element = item.select_one('h3.news-title_1YtI1 a')
                    if not title_element:
                        continue
                    
                    title = title_element.get_text().strip()
                    original_url = title_element['href']
                    
                    # 提取来源
                    source_element = item.select_one('.news-source_Xj4Dv .c-color-gray')
                    source = source_element.get_text().strip() if source_element else ''
                    
                    # 提取概要
                    summary_element = item.select_one('.content_BL3zl .c-font-normal.c-color-text')
                    summary = summary_element.get_text().strip() if summary_element else ''
                    
                    # 提取封面图片
                    image_element = item.select_one('.c-span3 img')
                    cover = image_element['src'] if image_element and 'src' in image_element.attrs else ''
                    
                    # 构建新闻数据字典
                    news_item = {
                        'title': title,
                        'summary': summary,
                        'cover': cover,
                        'url': original_url,
                        'source': source
                    }
                    
                    # 检查是否为有效数据（过滤脏数据）
                    if self.is_valid_news(news_item):
                        news_data.append(news_item)
                    else:
                        print(f"过滤脏数据：{title}")
                except Exception as e:
                    print(f"解析新闻项时出错：{e}")
                    continue
            
            print(f"共提取到 {len(news_data)} 条有效新闻数据")
            return news_data
            
        except Exception as e:
            print(f"抓取数据时出错：{e}")
            import traceback
            traceback.print_exc()
            return []

# 测试代码
if __name__ == "__main__":
    crawler = BaiduNewsCrawler()
    keyword = "宜宾"
    news = crawler.crawl(keyword)
    
    print(f"共获取到 {len(news)} 条关于'{keyword}'的新闻")
    for i, item in enumerate(news, 1):
        print(f"\n新闻 {i}:")
        print(f"标题: {item['title']}")
        print(f"概要: {item['summary']}")
        print(f"封面: {item['cover']}")
        print(f"原始URL: {item['url']}")
        print(f"来源: {item['source']}")
