@echo off
echo 🔧 设置 mscproject 环境
echo ====================================

echo 激活 mscproject 环境...
call conda activate mscproject

if errorlevel 1 (
    echo ❌ 无法激活环境，请检查环境是否存在
    echo 💡 创建环境: conda create -n mscproject python=3.12
    pause
    exit /b 1
)

echo ✅ 环境已激活

echo.
echo 📦 安装依赖包...
python install_deps.py

echo.
echo 🎯 设置完成！
echo 🚀 现在可以运行: streamlit run streamlit_app.py
pause