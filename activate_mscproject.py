#!/usr/bin/env python3
"""
激活 mscproject 环境的辅助脚本
"""
import subprocess
import sys
import os

def main():
    print("🔧 激活 mscproject 环境")
    print("=" * 40)
    
    # 检查当前环境
    print(f"当前 Python 路径: {sys.executable}")
    
    if "mscproject" in sys.executable:
        print("✅ 已经在 mscproject 环境中")
        
        # 检查关键包
        print("\n📦 检查关键包:")
        packages = ['tweepy', 'streamlit', 'pandas', 'plotly', 'emoji', 'torch', 'transformers']
        
        missing = []
        for pkg in packages:
            try:
                __import__(pkg)
                print(f"✅ {pkg}")
            except ImportError:
                print(f"❌ {pkg}")
                missing.append(pkg)
        
        if missing:
            print(f"\n⚠️  需要安装: {', '.join(missing)}")
            print("安装命令:")
            print(f"pip install {' '.join(missing)}")
        else:
            print("\n🎉 所有包都已安装，可以运行应用了！")
            print("运行命令: streamlit run streamlit_app.py")
    else:
        print("❌ 不在 mscproject 环境中")
        print("\n💡 请手动激活环境:")
        print("1. 打开新的命令行窗口")
        print("2. 运行: conda activate mscproject") 
        print("3. 然后运行: python activate_mscproject.py")

if __name__ == "__main__":
    main()