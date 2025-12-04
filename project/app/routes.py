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
        
        # 直接返回crawler获取的数据（已经是正确的格式）
        return jsonify({
            "status": "success",
            "data": news_data,
            "message": f"已获取到 {len(news_data)} 条关于'{keyword}'的新闻"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
