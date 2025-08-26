"""
Configuration File - Twitter Logical Fallacy Analyzer
Modify your configuration parameters here
"""
import os

# ====== Twitter API Configuration ======
# Get your Bearer Token from Twitter Developer Portal
# https://developer.twitter.com/en/portal/dashboard
BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "AAAAAAAAAAAAAAAAAAAAABG%2F2wEAAAAA0Sdnzemcyc9CrRsPfU%2BTqTApxB8%3D7q5YUyKA1uRX2xq8fxk1YmatjdkhI7jG8UXJeExV5WExP5zZ7w")

# ====== LLM Endpoint Configuration ======
# Hugging Face Inference Endpoint Configuration
LLM_ENDPOINT = os.getenv("LLM_ENDPOINT", "https://qkycwo2ozv96p97b.us-east-1.aws.endpoints.huggingface.cloud")
LLM_TOKEN = os.getenv("LLM_TOKEN", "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")

# ====== Model Configuration ======
# Path to your trained BERT model
MODEL_PATH = os.getenv("MODEL_PATH", "E:/wjjjjj/硕士ic/毕设/64+/dataset/合并/fallacy_model_8_1_4")

# ====== Data Configuration ======
# Directory for saving tweet data
CSV_DIR = os.getenv("CSV_DIR", "E:/wjjjjj/硕士ic/毕设/output1")

# Directory for saving analysis results
RESULT_DIR = os.getenv("RESULT_DIR", "E:/wjjjjj/硕士ic/毕设/output result")

# Limit for tweet fetching per session
TWEET_LIMIT = 500

# Maximum input length for model
MAX_LENGTH = 128

# ====== Logical Fallacy Label Mapping ======
LABEL_MAP = {
    0: 'Ad Hominem',
    1: 'Ad Populum', 
    2: 'Appeal to Emotion',
    3: 'False Dilemma',
    4: 'Faulty Generalization',
    5: 'False Causality',
    6: 'Appeal to Authority',
    7: 'No Fallacy'
}

# ====== Configuration Validation ======
def validate_config():
    """Validate configuration settings"""
    issues = []
    
    # Twitter Bearer Token updated, no need to check
    
    if LLM_TOKEN == "Please set your HF Token":
        issues.append("Please set a valid Hugging Face Token")
    
    if not LLM_ENDPOINT:
        issues.append("Please set LLM_ENDPOINT")
    
    return issues