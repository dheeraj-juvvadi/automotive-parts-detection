#!/usr/bin/env python3
"""
Test script for the AI Automotive Parts Detection API
"""
import base64
import requests
import json
import time

def test_nlp_detection():
    """Test NLP-based part detection"""
    print("🔍 Testing NLP Detection...")
    
    test_data = {
        'type': 'nlp',
        'text': 'I need to replace the air conditioning compressor in my car. The AC compressor is not working properly and needs to be fixed.'
    }
    
    try:
        response = requests.post('http://localhost:8000/api/analyze', json=test_data, timeout=10)
        result = response.json()
        print("✅ NLP Analysis Result:")
        print(json.dumps(result, indent=2))
        return result
    except Exception as e:
        print(f"❌ NLP Test Error: {e}")
        return None

def test_freecad_generation(parts_data):
    """Test FreeCAD code generation"""
    print("\n🔧 Testing FreeCAD Code Generation...")
    
    if not parts_data or not parts_data.get('success'):
        print("❌ No valid parts data for FreeCAD test")
        return
    
    test_data = {
        'parts': parts_data.get('detections', [])
    }
    
    try:
        response = requests.post('http://localhost:8000/api/freecad/generate', json=test_data, timeout=10)
        result = response.json()
        print("✅ FreeCAD Generation Result:")
        print(f"Success: {result.get('success')}")
        print(f"FreeCAD Available: {result.get('freecad_available')}")
        if result.get('freecad_code'):
            print("Generated FreeCAD Code (first 500 chars):")
            print(result['freecad_code'][:500] + "...")
        return result
    except Exception as e:
        print(f"❌ FreeCAD Generation Error: {e}")
        return None

def test_combined_analysis():
    """Test combined image + NLP analysis"""
    print("\n🎯 Testing Combined Analysis...")
    
    test_data = {
        'type': 'combined',
        'image': '',  # Would need actual image data
        'text': 'The compressor in this image needs replacement. It handles air conditioning refrigerant compression.'
    }
    
    try:
        response = requests.post('http://localhost:8000/api/analyze', json=test_data, timeout=10)
        result = response.json()
        print("✅ Combined Analysis Result:")
        print(json.dumps(result, indent=2))
        return result
    except Exception as e:
        print(f"❌ Combined Analysis Error: {e}")
        return None

def main():
    """Run all API tests"""
    print("🚀 Starting API Tests for AI Automotive Parts Detection System\n")
    
    # Test NLP detection
    nlp_result = test_nlp_detection()
    
    # Test FreeCAD generation if we have parts
    if nlp_result:
        test_freecad_generation(nlp_result)
    
    # Test combined analysis
    test_combined_analysis()
    
    print("\n✅ API Testing Complete!")

if __name__ == '__main__':
    main()
