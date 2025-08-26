#!/usr/bin/env python3
"""
测试 Hugging Face 云端模型
"""
import requests
import json

def test_llama_model():
    """测试 Llama LoRA 微调模型"""
    print("🦙 测试 Llama-3.1-8B-Instruct LoRA 微调模型")
    print("=" * 60)
    
    endpoint_url = "https://qkycwo2ozv96p97b.us-east-1.aws.endpoints.huggingface.cloud"
    token = "请设置您的HF Token"  # 需要设置实际的token
    
    # 8类逻辑谬误标签
    labels = [
        "ad hominem", "ad populum", "appeal to emotion", "false dilemma",
        "faulty generalization", "false causality", "appeal to authority", "no fallacy"
    ]
    
    system_inst = (
        "You are a strict classifier. Given a sentence, output EXACTLY ONE label from the list, "
        "and nothing else. Output must be one of: " + ", ".join(labels) + "."
    )
    
    # 测试文本
    test_texts = [
        "You're just saying that because you're stupid.",  # Ad Hominem
        "Everyone knows that this is the best way to do it.",  # Ad Populum
        "This makes me so angry, it must be wrong!",  # Appeal to Emotion
        "Either we ban all cars or we destroy the environment.",  # False Dilemma
        "The weather is nice today.",  # No Fallacy
    ]
    
    print(f"📡 Endpoint: {endpoint_url}")
    print(f"🧪 测试样本数: {len(test_texts)}")
    print(f"🎯 目标标签: {', '.join(labels)}")
    
    if token == "请设置您的HF Token":
        print("⚠️  请先设置正确的 HF Token")
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n--- 测试 {i}/{len(test_texts)} ---")
        print(f"输入: {text}")
        
        # 构建提示词
        prompt = f"{system_inst}\n\nSentence: {text}\nLabel:"
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 6,
                "do_sample": False,
                "temperature": 0.0,
                "top_p": 1.0
            }
        }
        
        try:
            response = requests.post(
                endpoint_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功响应")
                
                # 解析生成的文本
                if isinstance(result, list) and result and "generated_text" in result[0]:
                    output_text = result[0]["generated_text"]
                elif isinstance(result, dict) and "generated_text" in result:
                    output_text = result["generated_text"]
                else:
                    output_text = str(result)
                
                print(f"完整输出: {output_text}")
                
                # 提取标签
                if prompt in output_text:
                    generated_part = output_text.replace(prompt, "").strip()
                else:
                    generated_part = output_text
                
                print(f"📊 生成标签: '{generated_part}'")
                
                # 映射到已知标签
                generated_clean = generated_part.lower().strip()
                matched_label = None
                for label in labels:
                    if label in generated_clean or generated_clean in label:
                        matched_label = label
                        break
                
                if matched_label:
                    print(f"✅ 匹配标签: {matched_label}")
                else:
                    print(f"⚠️  未匹配到已知标签，默认为: no fallacy")
                    
            else:
                print(f"❌ 请求失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                
        except requests.exceptions.Timeout:
            print(f"❌ 请求超时")
        except Exception as e:
            print(f"❌ 请求错误: {e}")
    
    print(f"\n🎯 测试完成")
    print(f"💡 如果所有测试都成功，Llama LoRA 模型就可以正常使用了！")

if __name__ == "__main__":
    test_llama_model()