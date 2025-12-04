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
            
            # 查找新闻列表 - 尝试多种选择器
            news_items = []
            
            # 第一种选择器：针对可能的百度新闻页面结构
            selectors = [
                '.result-op.c-container.xpath-log.new-pmd',  # 主要选择器
                '.result-op.c-container',                     # 备用选择器1
                '.c-container.xpath-log',                     # 备用选择器2
                '.c-container'                                # 备用选择器3
            ]
            
            for selector in selectors:
                found_items = soup.select(selector)
                if found_items:
                    news_items = found_items
                    print(f"使用选择器 '{selector}' 找到 {len(news_items)} 个新闻项")
                    break
            
            if not news_items:
                print("未找到任何新闻项")
                return []
            
            # 存储提取的新闻数据
            news_data = []
            
            for item in news_items:
                try:
                    # 提取标题和URL（尝试多种方式）
                    title_element = None
                    title_selectors = [
                        'h3.news-title_1YtI1 a',   # 主要选择器
                        'h3 a',                     # 备用选择器1
                        '.t a'                      # 备用选择器2
                    ]
                    
                    for ts in title_selectors:
                        title_element = item.select_one(ts)
                        if title_element:
                            break
                    
                    if not title_element:
                        continue
                    
                    title = title_element.get_text().strip()
                    original_url = title_element['href']
                    
                    # 提取来源（尝试多种方式）
                    source = ''
                    source_selectors = [
                        '.news-source_Xj4Dv .c-color-gray',  # 主要选择器
                        '.c-color-gray',                     # 备用选择器1
                        '.news-source'                       # 备用选择器2
                    ]
                    
                    for ss in source_selectors:
                        source_element = item.select_one(ss)
                        if source_element:
                            source = source_element.get_text().strip()
                            break
                    
                    # 提取概要（尝试多种方式）
                    summary = ''
                    summary_selectors = [
                        '.content_BL3zl .c-font-normal.c-color-text',  # 主要选择器
                        '.c-font-normal.c-color-text',                   # 备用选择器1
                        '.c-abstract'                                    # 备用选择器2
                    ]
                    
                    for sum_sel in summary_selectors:
                        summary_element = item.select_one(sum_sel)
                        if summary_element:
                            summary = summary_element.get_text().strip()
                            break
                    
                    # 提取封面图片（尝试多种方式）
                    cover = ''
                    image_selectors = [
                        '.c-span3 img',  # 主要选择器
                        '.general_image_pic img',  # 备用选择器1
                        'img'  # 备用选择器2
                    ]
                    
                    for img_sel in image_selectors:
                        image_element = item.select_one(img_sel)
                        if image_element and 'src' in image_element.attrs:
                            cover = image_element['src']
                            break
                    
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
                    import traceback
                    traceback.print_exc()
                    continue
            
            print(f"共提取到 {len(news_data)} 条有效新闻数据")
            return news_data
            
        except Exception as e:
            print(f"抓取数据时出错：{e}")
            import traceback
            traceback.print_exc()
            return []
    
    def deep_crawl(self, url):
        """
        对指定URL进行深度采集，获取详细内容
        
        Args:
            url (str): 要深度采集的URL
            
        Returns:
            dict: 深度采集的数据，包含内容、作者、发布日期、标签和图片列表
        """
        try:
            # 发送HTTP请求
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            
            # 检查请求是否成功
            if response.status_code != 200:
                print(f"深度采集请求失败，状态码：{response.status_code}")
                return {}
            
            # 解析HTML内容
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取内容
            content = self.extract_content(soup)
            
            # 提取作者
            author = self.extract_author(soup)
            
            # 提取发布日期
            publish_date = self.extract_publish_date(soup)
            
            # 提取标签
            tags = self.extract_tags(soup)
            
            # 提取图片
            images = self.extract_images(soup)
            
            # 构建深度采集数据字典
            deep_data = {
                'content': content,
                'author': author,
                'publish_date': publish_date,
                'tags': tags,
                'images': images
            }
            
            return deep_data
            
        except Exception as e:
            print(f"深度采集时出错：{e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def extract_content(self, soup):
        """
        从HTML中提取内容
        
        Args:
            soup (BeautifulSoup): HTML解析对象
            
        Returns:
            str: 提取的内容
        """
        # 常见的文章内容选择器
        content_selectors = [
            '.article-content',  # 通用文章内容
            '.content',           # 通用内容
            '.main-content',      # 主要内容
            '.text',              # 文本内容
            '.article-body',      # 文章主体
            '.post-content',      # 帖子内容
            'article',            # HTML5 article标签
            '.news-content',      # 新闻内容
            '#article',           # 文章ID
        ]
        
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                # 清理内容，移除不需要的标签
                for script in content_element(['script', 'style', 'iframe', 'noscript']):
                    script.decompose()
                return content_element.get_text().strip()
        
        return ""
    
    def extract_author(self, soup):
        """
        从HTML中提取作者
        
        Args:
            soup (BeautifulSoup): HTML解析对象
            
        Returns:
            str: 提取的作者
        """
        # 常见的作者选择器
        author_selectors = [
            '.author',            # 通用作者
            '.byline',            # 署名
            '.writer',            # 作者
            '.source',            # 来源（可能包含作者）
            '.news-author',       # 新闻作者
            '.article-author',    # 文章作者
        ]
        
        for selector in author_selectors:
            author_element = soup.select_one(selector)
            if author_element:
                return author_element.get_text().strip()
        
        return ""
    
    def extract_publish_date(self, soup):
        """
        从HTML中提取发布日期
        
        Args:
            soup (BeautifulSoup): HTML解析对象
            
        Returns:
            str: 提取的发布日期
        """
        # 常见的发布日期选择器
        date_selectors = [
            '.date',              # 通用日期
            '.time',              # 时间
            '.publish-date',      # 发布日期
            '.news-date',         # 新闻日期
            '.article-date',      # 文章日期
            '.post-date',         # 帖子日期
        ]
        
        for selector in date_selectors:
            date_element = soup.select_one(selector)
            if date_element:
                return date_element.get_text().strip()
        
        # 尝试从meta标签中提取
        meta_date = soup.find('meta', property='article:published_time') or soup.find('meta', itemprop='datePublished')
        if meta_date and 'content' in meta_date.attrs:
            return meta_date['content']
        
        return ""
    
    def extract_tags(self, soup):
        """
        从HTML中提取标签
        
        Args:
            soup (BeautifulSoup): HTML解析对象
            
        Returns:
            list: 提取的标签列表
        """
        # 常见的标签选择器
        tag_selectors = [
            '.tags a',            # 标签链接
            '.tag-list a',        # 标签列表
            '.article-tags a',    # 文章标签
            '.post-tags a',       # 帖子标签
            '.meta-tags a',       # 元数据标签
        ]
        
        tags = []
        for selector in tag_selectors:
            tag_elements = soup.select(selector)
            if tag_elements:
                tags = [tag.get_text().strip() for tag in tag_elements if tag.get_text().strip()]
                break
        
        return tags
    
    def extract_images(self, soup):
        """
        从HTML中提取图片URL
        
        Args:
            soup (BeautifulSoup): HTML解析对象
            
        Returns:
            list: 提取的图片URL列表
        """
        # 提取所有img标签
        img_tags = soup.find_all('img')
        images = []
        
        for img in img_tags:
            if 'src' in img.attrs:
                src = img['src']
                # 过滤掉小图标和无效图片
                if src and not src.endswith(('.ico', '.svg')) and 'data:' not in src:
                    # 处理相对路径
                    if not src.startswith(('http://', 'https://')):
                        # 简单处理，实际应用中可能需要更复杂的URL解析
                        pass
                    images.append(src)
        
        # 去重
        return list(set(images))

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
