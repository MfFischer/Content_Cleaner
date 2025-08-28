#!/usr/bin/env python3
"""
Demo script to test the Content-Cleaner API functionality.
This script demonstrates all API endpoints and error conditions.
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://127.0.0.1:8000"
VALID_TOKEN = "lightweb_challenge_2025"
INVALID_TOKEN = "invalid-token"

def test_endpoint(name: str, method: str, endpoint: str, headers: Dict[str, str] = None, data: Dict[str, Any] = None) -> None:
    """Test an API endpoint and display results."""
    print(f"\n🧪 Testing: {name}")
    print(f"   {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        elif method == "POST":
            response = requests.post(f"{BASE_URL}{endpoint}", headers=headers, json=data)
        
        print(f"   Status: {response.status_code}")
        
        try:
            result = response.json()
            print(f"   Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
        except:
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   Error: {e}")

def demo_all_endpoints():
    """Demonstrate all API endpoints and error conditions."""
    
    print("🚀 Content-Cleaner API Demo")
    print("=" * 50)
    
    # 1. Health Check
    test_endpoint(
        "Health Check", 
        "GET", 
        "/"
    )
    
    # 2. Swagger Documentation
    test_endpoint(
        "Swagger Docs", 
        "GET", 
        "/docs"
    )
    
    # 3. Web GUI
    test_endpoint(
        "Web GUI", 
        "GET", 
        "/gui"
    )
    
    # 4. Valid Clean Request
    test_endpoint(
        "Valid Clean Request",
        "POST",
        "/clean",
        headers={
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-Type": "application/json"
        },
        data={
            "text": "<div><p>Hello—world</p><span style=\"color: red;\">test</span></div><p></p>Some--text with   spaces"
        }
    )
    
    # 5. Missing Authorization (403)
    test_endpoint(
        "Missing Authorization (403)",
        "POST",
        "/clean",
        headers={"Content-Type": "application/json"},
        data={"text": "test"}
    )
    
    # 6. Invalid Token (401)
    test_endpoint(
        "Invalid Token (401)",
        "POST",
        "/clean",
        headers={
            "Authorization": f"Bearer {INVALID_TOKEN}",
            "Content-Type": "application/json"
        },
        data={"text": "test"}
    )
    
    # 7. Invalid JSON (400)
    test_endpoint(
        "Invalid Request Format (400)",
        "POST",
        "/clean",
        headers={
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-Type": "application/json"
        },
        data={"wrong_field": "test"}
    )
    
    # 8. Rate Limiting Test (429)
    print(f"\n🧪 Testing: Rate Limiting (429)")
    print("   Making 65 rapid requests to trigger rate limit...")
    
    rate_limit_triggered = False
    for i in range(65):
        try:
            response = requests.post(
                f"{BASE_URL}/clean",
                headers={
                    "Authorization": f"Bearer {VALID_TOKEN}",
                    "Content-Type": "application/json"
                },
                json={"text": f"test {i}"}
            )
            
            if response.status_code == 429:
                print(f"   ✅ Rate limit triggered at request {i+1}")
                print(f"   Status: {response.status_code}")
                try:
                    result = response.json()
                    print(f"   Response: {json.dumps(result, indent=2)}")
                except:
                    print(f"   Response: {response.text}")
                rate_limit_triggered = True
                break
                
        except Exception as e:
            print(f"   Error at request {i+1}: {e}")
            break
    
    if not rate_limit_triggered:
        print("   ⚠️  Rate limit not triggered (may need to adjust timing)")

def demo_text_cleaning():
    """Demonstrate various text cleaning scenarios."""
    
    print("\n\n🧽 Text Cleaning Demonstrations")
    print("=" * 50)
    
    test_cases = [
        {
            "name": "Unicode Watermarks",
            "text": "Hello—world with invisible\u200Bspaces\u00A0here"
        },
        {
            "name": "HTML Garbage Tags",
            "text": "<div><p>Content</p><span style=\"color: red;\">styled</span></div><p></p>"
        },
        {
            "name": "Multiple Dashes",
            "text": "Some--text with---multiple----dashes"
        },
        {
            "name": "Smart Quotes",
            "text": "Smart "quotes" and 'apostrophes' everywhere"
        },
        {
            "name": "Mixed Problems",
            "text": "<div style=\"margin: 10px;\"><p>Hello—world</p><span style=\"color: red;\">test</span><p></p>Some--text with   spaces</div>"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n📝 {test_case['name']}:")
        print(f"   Input:  {repr(test_case['text'])}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/clean",
                headers={
                    "Authorization": f"Bearer {VALID_TOKEN}",
                    "Content-Type": "application/json"
                },
                json={"text": test_case['text']}
            )
            
            if response.status_code == 200:
                result = response.json()
                cleaned = result['clean']
                print(f"   Output: {repr(cleaned)}")
                
                # Calculate reduction
                original_len = len(test_case['text'])
                cleaned_len = len(cleaned)
                reduction = original_len - cleaned_len
                percent = (reduction / original_len * 100) if original_len > 0 else 0
                
                print(f"   Stats:  {original_len} → {cleaned_len} chars ({reduction} removed, {percent:.1f}% reduction)")
            else:
                print(f"   Error:  {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"   Error:  {e}")

if __name__ == "__main__":
    print("🎯 Content-Cleaner API Demo Script")
    print("Make sure the server is running: python main.py")
    print("Server should be available at: http://127.0.0.1:8000")
    
    # Wait a moment for user to start server if needed
    input("\nPress Enter when server is ready...")
    
    # Run all demos
    demo_all_endpoints()
    demo_text_cleaning()
    
    print("\n✅ Demo completed!")
    print("Visit http://127.0.0.1:8000/gui for the web interface")
    print("Visit http://127.0.0.1:8000/docs for Swagger documentation")
