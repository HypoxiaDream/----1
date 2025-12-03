@echo off
cd /d "%~dp0"
echo 正在运行权限控制功能测试...
echo =

python test_permissions.py

echo =
echo 测试完成！按任意键退出...
pause > nul