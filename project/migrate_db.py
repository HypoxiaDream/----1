from app import create_app, db
from flask_migrate import Migrate, upgrade, migrate

app = create_app()
with app.app_context():
    # 初始化迁移
    migrate_obj = Migrate(app, db)
    # 创建迁移脚本
    migrate(message='Add crawled items models')
    # 应用迁移
    upgrade()
    print('迁移创建并应用成功！')
