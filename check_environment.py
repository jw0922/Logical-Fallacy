#!/usr/bin/env python3
"""
环境检查脚本 - Twitter 逻辑谬误分析器
检查运行所需的依赖和配置
"""
import sys
import os
import importlib

def check_python_version():
    """检查Python版本"""
    print("🐍 检查 Python 版本...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - 需要 Python 3.7+")
        return False

def check_dependencies():
    """检查必要的Python包"""
    print("\n📦 检查依赖包...")
    
    required_packages = [
        "streamlit",
        "pandas", 
        "plotly",
        "tweepy",
        "emoji",
        "torch",
        "transformers"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package) 
            print(f"✅ {package} - OK")
        except ImportError:
            print(f"❌ {package} - 未安装")
            missing_packages.append(package)
    
    return missing_packages

def check_files():
    """检查必要文件"""
    print("\n📁 检查项目文件...")
    
    required_files = [
        "streamlit_app.py",
        "model_runner.py", 
        "config.py"
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} - OK")
        else:
            print(f"❌ {file} - 不存在")
            missing_files.append(file)
    
    return missing_files

def check_config():
    """检查配置"""
    print("\n⚙️  检查配置...")
    
    try:
        from config import validate_config
        issues = validate_config()
        
        if not issues:
            print("✅ 配置检查通过")
            return True
        else:
            print("⚠️  配置问题:")
            for issue in issues:
                print(f"  - {issue}")
            return False
    except Exception as e:
        print(f"❌ 配置检查失败: {e}")
        return False

def main():
    """主检查函数"""
    print("🔍 Twitter 逻辑谬误分析器 - 环境检查")
    print("=" * 50)
    
    # 检查Python版本
    python_ok = check_python_version()
    
    # 检查依赖
    missing_packages = check_dependencies()
    
    # 检查文件
    missing_files = check_files()
    
    # 检查配置
    config_ok = check_config()
    
    print("\n" + "=" * 50)
    print("📋 检查总结:")
    
    all_good = True
    
    if not python_ok:
        print("❌ Python 版本不符合要求")
        all_good = False
    
    if missing_packages:
        print(f"❌ 缺少依赖包: {', '.join(missing_packages)}")
        print("   安装命令: pip install " + " ".join(missing_packages))
        all_good = False
    
    if missing_files:
        print(f"❌ 缺少项目文件: {', '.join(missing_files)}")
        all_good = False
    
    if not config_ok:
        print("❌ 配置问题，请检查 config.py")
        all_good = False
    
    if all_good:
        print("🎉 所有检查通过！可以运行应用了")
        print("🚀 运行命令: python run_app.py")
    else:
        print("⚠️  请解决上述问题后再运行应用")
    
    print("=" * 50)

if __name__ == "__main__":
    main()