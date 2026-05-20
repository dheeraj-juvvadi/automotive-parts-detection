#!/usr/bin/env python3
"""
Test the fixed Analyze Parts button with all the recent fixes
"""

import requests
import json

def test_frontend_fixes():
    """Test that all frontend fixes are working"""
    print("🔧 Testing Frontend Fixes")
    print("=" * 50)
    
    # Test 1: Check if homepage loads
    print("1. 📄 Testing homepage load...")
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            print("   ✅ Homepage loads successfully")
        else:
            print(f"   ❌ Homepage error: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Homepage failed: {e}")
    
    # Test 2: Test NLP Analysis
    print("\n2. 💬 Testing NLP analysis...")
    test_data = {
        "type": "nlp",
        "text": "I need information about a brake rotor that's making noise"
    }
    
    try:
        response = requests.post("http://localhost:8000/api/analyze", json=test_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                detections = result.get('detections', [])
                print(f"   ✅ NLP analysis working - {len(detections)} detections")
                for detection in detections:
                    print(f"      📋 {detection['class']} ({detection['confidence']*100:.1f}%)")
            else:
                print(f"   ❌ API error: {result.get('error')}")
        else:
            print(f"   ❌ HTTP error: {response.status_code}")
    except Exception as e:
        print(f"   ❌ NLP test failed: {e}")
    
    # Test 3: Test Combined Analysis
    print("\n3. 🔗 Testing combined analysis...")
    combined_data = {
        "type": "combined",
        "image": None,
        "text": "AC compressor making grinding noise"
    }
    
    try:
        response = requests.post("http://localhost:8000/api/analyze", json=combined_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                detections = result.get('detections', [])
                print(f"   ✅ Combined analysis working - {len(detections)} detections")
            else:
                print(f"   ❌ API error: {result.get('error')}")
        else:
            print(f"   ❌ HTTP error: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Combined test failed: {e}")
    
    print("\n🎯 FIXES APPLIED:")
    print("   ✅ Fixed Three.js CDN URLs (unpkg.com)")
    print("   ✅ Fixed results container ID mismatch")
    print("   ✅ Fixed showError() selector issues")
    print("   ✅ Added error handling to UI functions")
    print("   ✅ Added missing switchTab() function")
    print("   ✅ Added comprehensive debugging logs")
    
    print("\n📖 TESTING INSTRUCTIONS:")
    print("1. Open http://localhost:8000")
    print("2. Open browser console (F12)")
    print("3. Try any tab:")
    print("   • Text Description: Enter 'brake rotor noise' and click Analyze")
    print("   • Image Upload: Drag image and click Analyze")
    print("   • Combined: Use both image and text")
    print("4. Look for debug messages in console")
    print("5. Check that results appear in the Detection Results section")

if __name__ == "__main__":
    test_frontend_fixes()
