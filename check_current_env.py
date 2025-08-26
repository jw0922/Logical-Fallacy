#!/usr/bin/env python3
"""
检查当前环境状态
"""
import sys
import os

def main():
    print("🔍 当前环境检查")
    print("=" * 40)
    
    # 基本信息
    print(f"Python 版本: {sys.version}")
    print(f"Python 路径: {sys.executable}")
    print(f"工作目录: {os.getcwd()}")
    
    # 检查是否在 mscproject 环境中
    if "mscproject" in sys.executable:
        print("✅ 当前在 mscproject 环境中")
    elif "anaconda" in sys.executable:
        if "envs" in sys.executable:
            env_name = sys.executable.split("envs")[1].split(os.sep)[1] if "envs" in sys.executable else "unknown"
            print(f"⚠️  当前在 {env_name} 环境中，不是 mscproject")
        else:
            print("⚠️  当前在 Anaconda base 环境中，不是 mscproject")
    else:
        print("❓ 未知环境")
    
    print("\n📦 检查关键包:")
    
    # 检查关键包
    packages = ['tweepy', 'streamlit', 'pandas', 'plotly', 'emoji', 'torch', 'transformers']
    
    installed = []
    missing = []
    
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"✅ {pkg}")
            installed.append(pkg)
        except ImportError:
            print(f"❌ {pkg}")
            missing.append(pkg)
    
    print(f"\n📊 总结:")
    print(f"✅ 已安装: {len(installed)}/{len(packages)} 个包")
    if missing:
        print(f"❌ 缺失: {', '.join(missing)}")
    
    # 环境建议
    print(f"\n💡 建议:")
    if "mscproject" not in sys.executable:
        print("1. 激活 mscproject 环境:")
        print("   conda activate mscproject")
        print("2. 然后重新运行此检查")
    elif missing:
        print("在 mscproject 环境中安装缺失的包:")
        print(f"   pip install {' '.join(missing)}")
    else:
        print("🎉 环境配置完美！可以运行应用了")

if __name__ == "__main__":
    main()