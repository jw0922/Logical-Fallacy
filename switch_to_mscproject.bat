@echo off
echo 🔄 切换到 mscproject 环境
echo ========================================

echo 当前环境检查...
python check_current_env.py

echo.
echo 激活 mscproject 环境...
call conda activate mscproject

if errorlevel 1 (
    echo ❌ 无法激活 mscproject 环境
    echo 💡 请确认环境是否存在: conda env list
    pause
    exit /b 1
)

echo ✅ 已切换到 mscproject 环境

echo.
echo 检查 mscproject 环境中的包...
python check_current_env.py

echo.
echo 🎯 现在在 mscproject 环境中！
echo 🚀 可以尝试运行: streamlit run streamlit_app.py
pause