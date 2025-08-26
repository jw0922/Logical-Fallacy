# model_runner.py
import os
import re
import tweepy
import emoji
import pandas as pd
# Remove no longer needed torch and transformers imports
# import torch
# from transformers import BertTokenizer, BertForSequenceClassification

# ====== Import Configuration ======
from config import (
    BEARER_TOKEN, TWEET_LIMIT, CSV_DIR, RESULT_DIR, LABEL_MAP, validate_config,
    LLM_ENDPOINT, LLM_TOKEN
)
import requests
import json
import re

# Validate configuration
config_issues = validate_config()
if config_issues:
    print("⚠️  Configuration Issues:")
    for issue in config_issues:
        print(f"  - {issue}")
    print("Please check config.py file")

# ====== LLM Model Configuration ======
print("[INFO] 🦙 Using Llama-3.1-8B-Instruct LoRA fine-tuned model")
print(f"[INFO] Endpoint: {LLM_ENDPOINT}")

# 8 logical fallacy labels (must correspond with LABEL_MAP)
LABELS = [
    "ad hominem", "ad populum", "appeal to emotion", "false dilemma",
    "faulty generalization", "false causality", "appeal to authority", "no fallacy"
]
LABEL_SET = {s.lower(): s for s in LABELS}

# System instruction
SYSTEM_INST = (
    "You are a strict classifier. Given a sentence, output EXACTLY ONE label from the list, "
    "and nothing else. Output must be one of: " + ", ".join(LABELS) + "."
)

# ====== Result Caching Functionality ======
def save_analysis_result(username, df, stats=None):
    """Save analysis results to local storage"""
    try:
        # Ensure result directory exists
        os.makedirs(RESULT_DIR, exist_ok=True)
        
        # Generate file names
        result_file = os.path.join(RESULT_DIR, f"{username}_analysis_result.csv")
        stats_file = os.path.join(RESULT_DIR, f"{username}_stats.json")
        
        # Save DataFrame
        df.to_csv(result_file, index=False, encoding='utf-8')
        print(f"[INFO] 💾 Analysis results saved to: {result_file}")
        
        # Save statistics (if provided)
        if stats:
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
            print(f"[INFO] 📊 Statistics saved to: {stats_file}")
            
        return True
    except Exception as e:
        print(f"[ERROR] Failed to save analysis results: {e}")
        return False

def load_analysis_result(username):
    """Load analysis results from local storage"""
    try:
        result_file = os.path.join(RESULT_DIR, f"{username}_analysis_result.csv")
        stats_file = os.path.join(RESULT_DIR, f"{username}_stats.json")
        
        if not os.path.exists(result_file):
            return None, None
        
        # Load DataFrame
        df = pd.read_csv(result_file, encoding='utf-8')
        print(f"[INFO] 📂 Analysis results loaded from cache: {result_file}")
        print(f"[INFO] 📈 Loaded {len(df)} analyzed tweets")
        
        # Load statistics (if exists)
        stats = None
        if os.path.exists(stats_file):
            with open(stats_file, 'r', encoding='utf-8') as f:
                stats = json.load(f)
            print(f"[INFO] 📊 Statistics loaded")
        
        return df, stats
    except Exception as e:
        print(f"[ERROR] Failed to load analysis results: {e}")
        return None, None

def check_analysis_cache(username):
    """Check if analysis result cache exists"""
    result_file = os.path.join(RESULT_DIR, f"{username}_analysis_result.csv")
    return os.path.exists(result_file)

# ====== Text Cleaning ======
def clean_text(text):
    """Intelligently clean tweet text"""
    # Save original text for checking
    original_text = text
    
    # Remove links
    text = re.sub(r"http\S+|www\S+|https?\S+", "", text)
    
    # Remove emojis but keep text content
    text = emoji.replace_emoji(text, replace="")
    
    # Keep hashtag text content, only remove # symbol
    text = re.sub(r"#(\w+)", r"\1", text)
    
    # Remove excess whitespace
    text = re.sub(r"\s+", " ", text).strip()
    
    # Remove retweet marker "RT " 
    text = re.sub(r"^RT\s+", "", text)
    
    return text

def is_valid_tweet(text, min_length=10):
    """Check if tweet is valid"""
    if not text or len(text.strip()) < min_length:
        return False
    
    # Check if contains only links and symbols
    cleaned = re.sub(r"[^\w\s]", "", text)
    if len(cleaned.strip()) < 5:
        return False
    
    # Check if mainly numbers
    if re.match(r"^\d+\s*$", text.strip()):
        return False
        
    return True

# ====== Helper Functions ======
def _map_to_label_index(text: str) -> int:
    """Map generated text to label index"""
    ans = (text or "").strip().lower()
    ans = re.sub(r"[^a-z ]", "", ans).strip()
    
    # Exact match
    if ans in LABEL_SET:
        return LABELS.index(LABEL_SET[ans])
    
    # Loose inclusion matching
    for k in LABEL_SET:
        if k in ans or ans in k:
            return LABELS.index(LABEL_SET[k])
    
    # Fallback return "no fallacy"
    return LABELS.index("no fallacy")

# ====== Model Prediction ======
def predict(text: str) -> int:
    if LLM_TOKEN == "Please set your HF Token":
        print("[INFO] 🔧 HF Token not configured, skipping model call")
        return LABELS.index("no fallacy")

    # Light cleaning to avoid strange characters messing up the prompt
    try:
        clean_text_input = text.encode('utf-8', 'ignore').decode('utf-8').strip()
        if not clean_text_input:
            return LABELS.index("no fallacy")
    except Exception:
        return LABELS.index("no fallacy")

    prompt = f"{SYSTEM_INST}\n\nSentence: {clean_text_input}\nLabel:"

    headers = {
        "Authorization": f"Bearer {LLM_TOKEN}",
        "Content-Type": "application/json"
    }

    # ❗Don't pass temperature; use greedy decoding to avoid TGI errors
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 6,
            "do_sample": False,        # Greedy
            "return_full_text": False  # Only return generated part
        }
    }

    try:
        r = requests.post(LLM_ENDPOINT, headers=headers, json=payload, timeout=30)
        # If you want to confirm payload is correct, uncomment this line:
        # print("[DEBUG] payload:", payload)
        r.raise_for_status()
        data = r.json()

        if isinstance(data, list) and data and "generated_text" in data[0]:
            out = data[0]["generated_text"].strip()
        elif isinstance(data, dict) and "generated_text" in data:
            out = data["generated_text"].strip()
        else:
            print(f"[DEBUG] Unknown response format: {data}")
            out = str(data)

        # Extract and map label
        label_idx = _map_to_label_index(out)
        return label_idx

    except Exception as e:
        # Print server response for debugging
        try:
            print("[ERR] HF Response:", r.text)
        except:
            pass
        print(f"[WARN] Remote classification failed, fallback to no fallacy: {e}")
        return LABELS.index("no fallacy")

# ====== Main Function ======
def run_analysis(username: str) -> pd.DataFrame:
    print(f"[INFO] Starting analysis of user @{username}'s tweets...")

    # First check if analysis result cache exists
    print(f"[INFO] 🔍 Checking analysis result cache...")
    cached_df, cached_stats = load_analysis_result(username)
    if cached_df is not None:
        print(f"[INFO] 🎉 Found complete analysis result cache! Using directly, skipping tweet fetching and analysis")
        return cached_df

    # Ensure output folder exists
    try:
    os.makedirs(CSV_DIR, exist_ok=True)
        print(f"[INFO] Data storage directory: {CSV_DIR}")
    except Exception as e:
        print(f"[ERROR] Cannot create storage directory: {e}")
        return pd.DataFrame(columns=["content", "label_name"])

    csv_path = os.path.join(CSV_DIR, f"{username}_raw_tweets.csv")

    # Check if cached CSV file exists
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            print(f"[INFO] ✅ Found cache file, loading... ({len(df)} tweets)")
            print(f"[INFO] File path: {csv_path}")
        except Exception as e:
            print(f"[ERROR] Cache file corrupted, re-fetching: {e}")
            # If cache file is corrupted, delete it and re-fetch
            try:
                os.remove(csv_path)
            except:
                pass
            df = None
    else:
        print(f"[INFO] 📡 No cache file found, starting to fetch from Twitter API...")
        df = None

    # If no valid cache data, use API to fetch
    if df is None:
        try:
            # Initialize Twitter client
            client = tweepy.Client(bearer_token=BEARER_TOKEN)
            print(f"[INFO] Twitter API client initialized successfully")
            
            # Get user information
            print(f"[INFO] Looking for user @{username}...")
            user_result = client.get_user(username=username)
            if not user_result.data:
                print(f"[ERROR] ❌ User @{username} does not exist")
                return pd.DataFrame(columns=["content", "label_name"])
            
            user = user_result.data
            print(f"[INFO] ✅ Found user: @{user.username} ({user.name})")
            
            # Fetch tweets (support pagination for more tweets)
            print(f"[INFO] Fetching latest {TWEET_LIMIT} tweets...")
            
            all_tweets = []
            next_token = None
            total_fetched = 0
            max_per_request = 100  # Twitter API single request limit
            
            # Paginated tweet fetching
            while total_fetched < TWEET_LIMIT:
                remaining = min(max_per_request, TWEET_LIMIT - total_fetched)
                
                try:
        tweets = client.get_users_tweets(
            id=user.id,
                        max_results=remaining,
                        tweet_fields=["text", "created_at", "public_metrics", "lang"],
                        exclude=["retweets", "replies"],
                        expansions=["referenced_tweets.id"],
                        pagination_token=next_token
        )

        if not tweets.data:
                        print(f"[INFO] User only has {total_fetched} available tweets")
                        break
                    
                    all_tweets.extend(tweets.data)
                    total_fetched += len(tweets.data)
                    
                    print(f"[INFO] Fetched {total_fetched}/{TWEET_LIMIT} tweets...")
                    
                    # Check if there's a next page
                    if hasattr(tweets, 'meta') and 'next_token' in tweets.meta:
                        next_token = tweets.meta['next_token']
                    else:
                        print(f"[INFO] Fetched all available tweets, total {total_fetched}")
                        break
                        
                except Exception as e:
                    print(f"[WARNING] Pagination fetch error: {e}")
                    break
            
            if not all_tweets:
                print(f"[WARNING] ⚠️  User @{username} has no available tweets")
                return pd.DataFrame(columns=["content", "label_name"])
            
            # Filter and save tweet data
            tweet_data = []
            filtered_count = 0
            
            print(f"[INFO] Filtering tweet quality...")
            for tweet in all_tweets:
                original_text = tweet.text
                
                # Skip obvious retweet content
                if original_text.startswith('RT @'):
                    filtered_count += 1
                    continue
                
                # Skip tweets with only links
                text_without_links = re.sub(r"http\S+|www\S+|https?\S+", "", original_text).strip()
                if len(text_without_links) < 10:
                    filtered_count += 1
                    continue
                
                # Skip tweets that are mainly @usernames
                text_without_mentions = re.sub(r"@\w+", "", text_without_links).strip()
                if len(text_without_mentions) < 5:
                    filtered_count += 1
                    continue
                
                # Check language (if available)
                tweet_lang = getattr(tweet, 'lang', 'unknown')
                
                tweet_data.append({
                    "content": original_text,
                    "created_at": getattr(tweet, 'created_at', ''),
                    "id": tweet.id,
                    "lang": tweet_lang
                })
            
            if not tweet_data:
                print(f"[WARNING] ⚠️  All tweets filtered, user @{username} has no valid text tweets")
                return pd.DataFrame(columns=["content", "label_name"])
            
            df = pd.DataFrame(tweet_data)
            
            # Save to CSV file
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')
            print(f"[INFO] ✅ Successfully fetched {len(all_tweets)} tweets, filtered {filtered_count} low-quality tweets")
            print(f"[INFO] Saved {len(df)} valid tweets to: {csv_path}")
            
        except tweepy.Unauthorized:
            print(f"[ERROR] ❌ Twitter API authentication failed, please check Bearer Token")
            return pd.DataFrame(columns=["content", "label_name"])
        except tweepy.NotFound:
            print(f"[ERROR] ❌ User @{username} does not exist")
            return pd.DataFrame(columns=["content", "label_name"])
        except tweepy.TooManyRequests:
            print(f"[ERROR] ❌ Too many API requests, please try again later")
            return pd.DataFrame(columns=["content", "label_name"])
        except Exception as e:
            print(f"[ERROR] ❌ Error occurred while fetching tweets: {e}")
            return pd.DataFrame(columns=["content", "label_name"])

    # Data preprocessing and model inference
    print(f"[INFO] 🧹 Starting data cleaning and fallacy detection...")
    try:
        # Clean text
    df["clean_content"] = df["content"].apply(clean_text)
        
        # Filter out invalid tweets after cleaning
        valid_mask = df["clean_content"].apply(is_valid_tweet)
        invalid_count = len(df) - valid_mask.sum()
        
        if invalid_count > 0:
            print(f"[INFO] Filtered out {invalid_count} invalid tweets after cleaning")
            df = df[valid_mask].reset_index(drop=True)
        
        if df.empty:
            print(f"[WARNING] ⚠️  All tweets invalid after cleaning, cannot perform analysis")
            return pd.DataFrame(columns=["content", "label_name"])
        
        print(f"[INFO] Valid tweet count: {len(df)}")
        
        # Model inference
        print(f"[INFO] 🦙 Starting logical fallacy detection (Llama LoRA mode)...")
    df["predicted_label"] = df["clean_content"].apply(predict)
        df["label_name"] = df["predicted_label"].map(LABEL_MAP)
        
        # Statistics
        fallacy_counts = df["label_name"].value_counts()
        print(f"[INFO] ✅ Analysis complete! Fallacy distribution:")
        for fallacy, count in fallacy_counts.items():
            print(f"[INFO]   - {fallacy}: {count} tweets")
        
        # Show some example tweets (for debugging)
        if len(df) > 0:
            print(f"[DEBUG] Example tweets:")
            for i, row in df.head(3).iterrows():
                print(f"[DEBUG]   Original: {row['content'][:80]}...")
                print(f"[DEBUG]   Cleaned: {row['clean_content'][:60]}...")
                print(f"[DEBUG]   Classification: {row['label_name']}")
                print()
        
        # Save analysis results to cache
        result_df = df[["content", "label_name"]]
        
        # Generate statistics
        stats = {
            "username": username,
            "total_tweets": len(result_df),
            "fallacy_distribution": fallacy_counts.to_dict(),
            "analysis_timestamp": pd.Timestamp.now().isoformat()
        }
        
        # Save to local cache
        save_success = save_analysis_result(username, result_df, stats)
        if save_success:
            print(f"[INFO] 💾 Analysis results cached, next analysis will use cached data directly")
        
        return result_df
        
    except Exception as e:
        print(f"[ERROR] ❌ Error occurred during data processing: {e}")
        return pd.DataFrame(columns=["content", "label_name"])
