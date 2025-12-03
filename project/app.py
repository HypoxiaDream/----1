# 导入必要的模块
from app import create_app

# 创建Flask应用实例
app = create_app()

# 启动应用
if __name__ == '__main__':
    app.run(debug=True)