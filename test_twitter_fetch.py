#!/usr/bin/env python3
"""
测试Twitter抓取功能
"""
from model_runner import run_analysis

def test_fetch():
    """测试重新抓取推文"""
    print("📡 测试重新抓取推文")
    print("=" * 40)
    
    username = "elonmusk"
    print(f"目标用户: @{username}")
    print(f"预期抓取: 500条推文")
    
    # 运行分析
    df = run_analysis(username)
    
    print(f"最终结果: {len(df)} 条有效推文")
    
    if len(df) > 0:
        print("\n📊 谬误分布:")
        fallacy_counts = df["label_name"].value_counts()
        for fallacy, count in fallacy_counts.items():
            print(f"  {fallacy}: {count} 条")
    
    return df

if __name__ == "__main__":
    test_fetch()