#!/usr/bin/env python3
"""
Quick test to verify steering rack detection and 3D visualization
"""

import requests
import json

def test_steering_rack():
    """Test steering rack detection and 3D model generation"""
    
    base_url = 'http://localhost:5001'
    
    print("🔧 Testing Steering Rack Detection & 3D Visualization")
    print("=" * 50)
    
    # Test NLP detection of steering rack
    nlp_data = {
        'type': 'nlp',
        'text': 'steering rack hydraulic power steering system tie rod ends ball joints rack and pinion'
    }
    
    print("📝 Testing NLP detection with steering rack description...")
    try:
        response = requests.post(f'{base_url}/api/analyze', json=nlp_data)
        result = response.json()
        
        if result['success'] and result['detections']:
            for detection in result['detections']:
                if 'steering_rack' in detection['class']:
                    print(f"✅ Detected: {detection['class']}")
                    print(f"   Confidence: {detection['confidence']:.2f}")
                    print(f"   Source: {detection['source']}")
                    
                    # Test FreeCAD generation
                    print("\n🔧 Testing FreeCAD code generation...")
                    freecad_data = {
                        'parts': [detection],
                        'complexity': 'detailed'
                    }
                    
                    freecad_response = requests.post(f'{base_url}/api/freecad/generate', json=freecad_data)
                    freecad_result = freecad_response.json()
                    
                    if freecad_result['success']:
                        print("✅ FreeCAD code generated successfully!")
                        print(f"   Code length: {len(freecad_result['freecad_code'])} characters")
                    else:
                        print(f"❌ FreeCAD generation failed: {freecad_result.get('error', 'Unknown error')}")
                    
                    return True
        
        print("❌ No steering rack detected in NLP analysis")
        print("Detected parts:", [d['class'] for d in result.get('detections', [])])
        return False
        
    except Exception as e:
        print(f"❌ Error testing steering rack: {e}")
        return False

def test_direct_steering_rack():
    """Test direct steering rack keyword"""
    print("\n🎯 Testing direct 'steering_rack' keyword...")
    
    nlp_data = {
        'type': 'nlp',
        'text': 'steering_rack'
    }
    
    try:
        response = requests.post('http://localhost:5001/api/analyze', json=nlp_data)
        result = response.json()
        
        if result['success']:
            print("✅ Direct keyword test successful")
            for detection in result.get('detections', []):
                print(f"   Detected: {detection['class']} ({detection['confidence']:.2f})")
            return True
        else:
            print(f"❌ Direct keyword test failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error in direct keyword test: {e}")
        return False

if __name__ == "__main__":
    success1 = test_steering_rack()
    success2 = test_direct_steering_rack()
    
    print("\n" + "=" * 50)
    if success1 or success2:
        print("🎉 Steering rack testing completed with some success!")
        print("\n💡 To see the 3D visualization:")
        print("   1. Open http://localhost:5001 in your browser")
        print("   2. Go to 'Text Description' tab")
        print("   3. Enter: 'steering rack power steering system'")
        print("   4. Click 'Analyze Input'")
        print("   5. The realistic 3D steering rack model will appear!")
    else:
        print("❌ All steering rack tests failed")
