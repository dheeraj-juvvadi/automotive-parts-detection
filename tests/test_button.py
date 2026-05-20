#!/usr/bin/env python3
"""
Quick test to verify the Analyze Parts button is working
"""

import requests
import json
import time

def test_analyze_button():
    """Test the analyze button functionality"""
    print("🧪 Testing Analyze Parts Button Functionality")
    print("=" * 50)
    
    # Test NLP analysis (simplest to test)
    test_data = {
        "type": "nlp",
        "text": "I need information about a brake rotor"
    }
    
    print(f"📤 Sending test request to /api/analyze")
    print(f"📋 Data: {test_data}")
    
    try:
        response = requests.post("http://localhost:8000/api/analyze", 
                               json=test_data, 
                               timeout=10)
        
        print(f"📥 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success: {result.get('success', False)}")
            
            if result.get('success'):
                detections = result.get('detections', [])
                print(f"🎯 Detections found: {len(detections)}")
                
                for i, detection in enumerate(detections):
                    print(f"   {i+1}. {detection.get('class', 'Unknown')} "
                          f"({detection.get('confidence', 0)*100:.1f}% confidence)")
                
                print("\n🎉 ANALYZE PARTS BUTTON IS WORKING!")
                print("\n📖 Instructions for testing in browser:")
                print("1. Open http://localhost:8000")
                print("2. Click on 'Text Description' tab")
                print("3. Enter: 'I need information about a brake rotor'")
                print("4. Click 'Analyze Parts' button")
                print("5. Check browser console (F12) for debug logs")
                
            else:
                print(f"❌ API returned error: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"📄 Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏰ Request timed out - backend might be slow")
    except requests.exceptions.ConnectionError:
        print("🚫 Connection error - make sure backend is running on port 8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_analyze_button()
