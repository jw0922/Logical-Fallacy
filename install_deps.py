#!/usr/bin/env python3
"""
在 mscproject 环境中安装依赖包
"""
import subprocess
import sys
import os

def main():
    print("🔧 在 mscproject 环境中安装依赖包")
    print("=" * 50)
    
    # 检查当前环境
    print(f"当前 Python 路径: {sys.executable}")
    print(f"当前工作目录: {os.getcwd()}")
    
    # 要安装的包
    packages = [
        'tweepy>=4.14.0',
        'streamlit>=1.28.0', 
        'pandas>=1.5.0',
        'plotly>=5.0.0',
        'emoji>=2.2.0',
        'torch>=1.13.0',
        'transformers>=4.21.0'
    ]
    
    print(f"\n📦 准备安装以下包:")
    for pkg in packages:
        print(f"  - {pkg}")
    
    # 安装包
    print("\n🚀 开始安装...")
    for pkg in packages:
        try:
            print(f"\n正在安装 {pkg}...")
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', pkg
            ], capture_output=True, text=True, check=True)
            print(f"✅ {pkg} 安装成功")
        except subprocess.CalledProcessError as e:
            print(f"❌ {pkg} 安装失败: {e}")
            print(f"错误输出: {e.stderr}")
        except Exception as e:
            print(f"❌ {pkg} 安装出错: {e}")
    
    print("\n" + "=" * 50)
    print("📋 验证安装结果...")
    
    # 验证安装
    test_imports = [
        ('tweepy', 'tweepy'),
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('plotly', 'plotly.express'),
        ('emoji', 'emoji'),
        ('torch', 'torch'),
        ('transformers', 'transformers')
    ]
    
    success_count = 0
    for name, module in test_imports:
        try:
            __import__(module)
            print(f"✅ {name} - 导入成功")
            success_count += 1
        except ImportError as e:
            print(f"❌ {name} - 导入失败: {e}")
    
    print(f"\n🎯 安装总结: {success_count}/{len(test_imports)} 个包可用")
    
    if success_count == len(test_imports):
        print("🎉 所有依赖安装成功！现在可以运行应用了")
        print("🚀 运行命令: streamlit run streamlit_app.py")
    else:
        print("⚠️  部分包安装失败，请检查错误信息")

if __name__ == "__main__":
    main()