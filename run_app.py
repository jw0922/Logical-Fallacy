#!/usr/bin/env python3
"""
启动 Twitter 逻辑谬误分析器
"""
import subprocess
import sys
import os

def main():
    """启动 Streamlit 应用"""
    print("🧠 启动 Twitter 逻辑谬误分析器...")
    print("=" * 50)
    
    # 检查必要的文件
    required_files = ["streamlit_app.py", "model_runner.py"]
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ 缺少必要文件: {file}")
            return
    
    print("✅ 所有必要文件存在")
    print("🚀 启动应用...")
    print("📖 应用将在浏览器中自动打开")
    print("🔗 如果没有自动打开，请访问: http://localhost:8501")
    print("=" * 50)
    
    try:
        # 启动 Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.address", "localhost",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 应用已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")

if __name__ == "__main__":
    main()