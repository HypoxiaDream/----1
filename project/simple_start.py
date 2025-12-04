import sys
import os

# 添加项目目录到Python路径
sys.path.append('d:\\C教程\\学校实训\\实训项目1\\project')

# 导入并运行应用程序
from app import create_app
app = create_app()
app.run(debug=True)