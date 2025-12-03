@echo off
REM 启动Flask应用的批处理文件
cd /d %~dp0
python -c "import sys; sys.path.insert(0, '.'); from app import create_app; app = create_app(); app.run(debug=True)"
pause