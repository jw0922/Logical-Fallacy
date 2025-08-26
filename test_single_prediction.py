#!/usr/bin/env python3
"""
测试单个推文的模型预测
"""
from model_runner import predict, clean_text

def test_single_prediction():
    """测试单个推文预测"""
    print("🧪 测试单个推文预测")
    print("=" * 40)
    
    # 测试文本
    test_texts = [
        "You're just saying that because you're stupid!",  # Ad Hominem
        "Everyone knows this is true.",  # Ad Populum  
        "This is a normal tweet about weather.",  # No Fallacy
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n--- 测试 {i} ---")
        print(f"原文: {text}")
        
        # 清洗文本
        cleaned = clean_text(text)
        print(f"清洗后: {cleaned}")
        
        # 预测
        try:
            result = predict(cleaned)
            print(f"预测结果: {result}")
            
            # 映射到标签名
            from config import LABEL_MAP
            label_name = LABEL_MAP.get(result, "Unknown")
            print(f"标签: {label_name}")
            
        except Exception as e:
            print(f"预测失败: {e}")

if __name__ == "__main__":
    test_single_prediction()