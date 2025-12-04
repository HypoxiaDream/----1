from flask import Blueprint, render_template, redirect, url_for, request, jsonify
from flask_login import login_required, logout_user
from app.models import SystemSetting, db
from app.crawler import BaiduNewsCrawler

# 创建蓝图
bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """首页路由，重定向到登录页面"""
    return redirect(url_for('auth.login'))

@bp.route('/logout')
@login_required
def logout():
    """退出登录"""
    logout_user()
    return redirect(url_for('auth.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    """数据报表页面"""
    # 创建一个settings对象（字典）来传递给模板
    settings = {
        'app_name': '政企智能舆情分析报告生成智能体应用系统'
    }
    return render_template('dashboard.html', settings=settings)

@bp.route('/reports')
@login_required
def reports():
    """最新报告页面"""
    # 创建一个settings对象（字典）来传递给模板
    settings = {
        'app_name': '舆情分析系统'
    }
    return render_template('reports.html', settings=settings)

@bp.route('/crawl_data', methods=['GET', 'POST'])
@login_required
def crawl_data():
    """数据抓取页面和API"""
    settings = {'app_name': '舆情分析系统'}
    results = []
    keyword = ''
    error = ''
    
    if request.method == 'POST':
        keyword = request.form.get('keyword', '')
        if keyword:
            try:
                crawler = BaiduNewsCrawler()
                results = crawler.crawl(keyword)
            except Exception as e:
                error = str(e)
                print(f"数据抓取错误：{error}")
    
    return render_template('crawl_data.html', settings=settings, results=results, keyword=keyword, error=error)

@bp.route('/api/crawl', methods=['POST'])
@login_required
def api_crawl():
    """数据抓取API接口"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        
        if not keyword:
            return jsonify({'error': '请提供关键字'}), 400
        
        # 创建爬虫实例并调用爬虫获取数据
        crawler = BaiduNewsCrawler()
        news_data = crawler.crawl(keyword)
        
        # 将抓取到的数据保存到数据库
        from app.models import CrawledItem
        saved_items = []
        for item in news_data:
            # 检查是否已经存在相同URL的记录
            existing_item = CrawledItem.query.filter_by(url=item['url']).first()
            if not existing_item:
                # 创建新的采集数据记录
                crawled_item = CrawledItem(
                    title=item['title'],
                    summary=item['summary'],
                    cover=item['cover'],
                    url=item['url'],
                    source=item['source']
                )
                db.session.add(crawled_item)
                # 提交以获取ID
                db.session.flush()
                # 将ID添加到返回数据中
                item['id'] = crawled_item.id
                saved_items.append(item)
            else:
                # 如果已存在，使用现有记录的ID
                item['id'] = existing_item.id
                saved_items.append(item)
        
        # 提交所有更改
        db.session.commit()
        
        # 返回带有ID的数据
        return jsonify({
            "status": "success",
            "data": saved_items,
            "message": f"已获取到 {len(saved_items)} 条关于'{keyword}'的新闻"
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@bp.route('/data-collection')
@login_required
def data_collection():
    """数据采集管理页面"""
    settings = {'app_name': '舆情分析系统'}
    return render_template('data_collection.html', settings=settings)

@bp.route('/api/save-crawled-items', methods=['POST'])
@login_required
def api_save_crawled_items():
    """保存采集的数据到数据库"""
    try:
        data = request.get_json()
        item_ids = data.get('items', [])
        
        if not item_ids:
            return jsonify({
                "status": "error",
                "message": "请提供要保存的数据"
            }), 400
        
        from app.models import CrawledItem, DeepCrawledItem, SavedDataItem
        saved_count = 0
        
        for item_id in item_ids:
            crawled_item = CrawledItem.query.get(item_id)
            if crawled_item and not crawled_item.is_saved:
                # 创建保存的最终数据记录
                saved_item = SavedDataItem(
                    original_id=crawled_item.id,
                    title=crawled_item.title,
                    summary=crawled_item.summary,
                    cover=crawled_item.cover,
                    url=crawled_item.url,
                    source=crawled_item.source
                )
                
                # 检查是否有深度采集数据
                if crawled_item.is_deep_crawled and crawled_item.deep_crawl:
                    deep_crawl = crawled_item.deep_crawl
                    saved_item.has_deep_data = True
                    saved_item.content = deep_crawl.content
                    saved_item.author = deep_crawl.author
                    saved_item.publish_date = deep_crawl.publish_date
                    saved_item.tags = deep_crawl.tags
                    saved_item.images = deep_crawl.images
                
                # 保存到数据库
                db.session.add(saved_item)
                
                # 更新原始采集项的状态
                crawled_item.is_saved = True
                saved_count += 1
        
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": f"已成功将 {saved_count} 条数据保存到数据库",
            "saved_count": saved_count
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/api/deep-crawl', methods=['POST'])
@login_required
def api_deep_crawl():
    """深度采集API接口"""
    try:
        data = request.get_json()
        url = data.get('url', '')
        crawled_item_id = data.get('id', None)
        
        if not url:
            return jsonify({'error': '请提供要深度采集的URL'}), 400
        
        # 创建爬虫实例并调用深度采集方法
        crawler = BaiduNewsCrawler()
        deep_data = crawler.deep_crawl(url)
        
        # 如果提供了crawled_item_id，更新数据库中的深度采集状态
        if crawled_item_id:
            from app.models import CrawledItem, DeepCrawledItem
            
            # 获取采集数据记录
            crawled_item = CrawledItem.query.get(crawled_item_id)
            if crawled_item:
                # 检查是否已经存在深度采集记录
                if crawled_item.deep_crawl:
                    # 更新现有记录
                    deep_item = crawled_item.deep_crawl
                    deep_item.content = deep_data.get('content', '')
                    deep_item.author = deep_data.get('author', '')
                    deep_item.tags = deep_data.get('tags', [])
                    deep_item.images = deep_data.get('images', [])
                else:
                    # 创建新的深度采集记录
                    deep_item = DeepCrawledItem(
                        crawled_item_id=crawled_item.id,
                        content=deep_data.get('content', ''),
                        author=deep_data.get('author', ''),
                        tags=deep_data.get('tags', []),
                        images=deep_data.get('images', [])
                    )
                    db.session.add(deep_item)
                
                # 更新深度采集状态
                crawled_item.is_deep_crawled = True
                db.session.commit()
        
        return jsonify({
            "status": "success",
            "data": deep_data,
            "message": "深度采集完成"
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/save-deep-crawl-data', methods=['POST'])
@login_required
def api_save_deep_crawl_data():
    """保存深度采集的数据到数据库"""
    try:
        data = request.get_json()
        item_id = data.get('id')
        deep_data = data.get('data')
        
        if not item_id or not deep_data:
            return jsonify({"status": "error", "message": "请提供完整的深度采集数据"}), 400
        
        from app.models import CrawledItem, DeepCrawledItem, SavedDataItem
        
        # 获取采集数据记录
        crawled_item = CrawledItem.query.get(item_id)
        if not crawled_item:
            return jsonify({"status": "error", "message": "未找到指定的采集数据"}), 404
        
        # 检查是否已经存在深度采集记录
        if crawled_item.deep_crawl:
            # 更新现有记录
            deep_item = crawled_item.deep_crawl
            deep_item.content = deep_data.get('content', '')
            deep_item.author = deep_data.get('author', '')
            deep_item.tags = deep_data.get('tags', [])
            deep_item.images = deep_data.get('images', [])
        else:
            # 创建新的深度采集记录
            deep_item = DeepCrawledItem(
                crawled_item_id=crawled_item.id,
                content=deep_data.get('content', ''),
                author=deep_data.get('author', ''),
                tags=deep_data.get('tags', []),
                images=deep_data.get('images', [])
            )
            db.session.add(deep_item)
        
        # 更新深度采集状态
        crawled_item.is_deep_crawled = True
        
        # 检查是否已经保存到最终数据表
        if not crawled_item.is_saved:
            # 创建保存的最终数据记录
            saved_item = SavedDataItem(
                original_id=crawled_item.id,
                title=crawled_item.title,
                summary=crawled_item.summary,
                cover=crawled_item.cover,
                url=crawled_item.url,
                source=crawled_item.source,
                has_deep_data=True,
                content=deep_data.get('content', ''),
                author=deep_data.get('author', ''),
                tags=deep_data.get('tags', []),
                images=deep_data.get('images', [])
            )
            db.session.add(saved_item)
            
            # 更新原始采集项的状态
            crawled_item.is_saved = True
        
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": "深度采集数据保存成功"
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/api/save-to-database', methods=['POST'])
@login_required
def api_save_to_database():
    """将采集的数据保存到数据库"""
    try:
        data = request.get_json()
        item_ids = data.get('ids', [])
        
        if not item_ids:
            return jsonify({"status": "error", "message": "请选择要保存的数据"}), 400
        
        from app.models import CrawledItem, DeepCrawledItem, SavedDataItem
        saved_count = 0
        
        for item_id in item_ids:
            crawled_item = CrawledItem.query.get(item_id)
            if crawled_item and not crawled_item.is_saved:
                # 创建保存的最终数据记录
                saved_item = SavedDataItem(
                    original_id=crawled_item.id,
                    title=crawled_item.title,
                    summary=crawled_item.summary,
                    cover=crawled_item.cover,
                    url=crawled_item.url,
                    source=crawled_item.source
                )
                
                # 检查是否有深度采集数据
                if crawled_item.is_deep_crawled and crawled_item.deep_crawl:
                    deep_crawl = crawled_item.deep_crawl
                    saved_item.has_deep_data = True
                    saved_item.content = deep_crawl.content
                    saved_item.author = deep_crawl.author
                    saved_item.publish_date = deep_crawl.publish_date
                    saved_item.tags = deep_crawl.tags
                    saved_item.images = deep_crawl.images
                
                # 保存到数据库
                db.session.add(saved_item)
                
                # 更新原始采集项的状态
                crawled_item.is_saved = True
                saved_count += 1
        
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": f"已成功将 {saved_count} 条数据保存到数据库",
            "saved_count": saved_count
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
