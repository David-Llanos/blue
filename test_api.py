#!/usr/bin/env python3
"""
Test Gemini API access without using video quota
"""
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

def test_gemini_text_api(api_key: str):
    """Test basic Gemini text generation to verify API access"""
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    data = {
        "contents": [{
            "parts": [{"text": "Say 'API test successful' in exactly 3 words"}]
        }]
    }
    
    response = requests.post(f"{url}?key={api_key}", headers=headers, json=data)
    
    if response.status_code == 200:
        result = response.json()
        text = result['candidates'][0]['content']['parts'][0]['text']
        print(f"✅ API Access OK: {text.strip()}")
        return True
    else:
        print(f"❌ API Error: {response.status_code}")
        print(f"Response: {response.text}")
        return False

def test_gemini_quota_info(api_key: str):
    """Check available video models"""
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    
    response = requests.get(f"{url}?key={api_key}")
    
    if response.status_code == 200:
        models = response.json().get('models', [])
        video_models = [m for m in models if 'veo' in m.get('name', '').lower()]
        print(f"✅ Total models: {len(models)}")
        print(f"📹 Video models available: {len(video_models)}")
        for model in video_models:
            name = model.get('name', 'Unknown')
            methods = model.get('supportedGenerationMethods', [])
            print(f"   - {name} ({methods})")
        return True
    else:
        print(f"❌ Models API Error: {response.status_code}")
        return False

def main():
    # Load environment
    BASE = Path(__file__).resolve().parent
    load_dotenv(BASE / ".env")
    
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        return
    
    print("🧪 Testing Gemini API Access...")
    print(f"🔑 API Key: {api_key[:8]}...{api_key[-4:]}")
    print()
    
    # Test basic API access
    if test_gemini_text_api(api_key):
        print()
        # Test model availability
        test_gemini_quota_info(api_key)
    
    print("\n✨ Test complete!")

if __name__ == "__main__":
    main()