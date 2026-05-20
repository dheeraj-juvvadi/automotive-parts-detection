#!/usr/bin/env python3
"""
Test script to demonstrate the improved 3D visualization
"""

import requests
import json

def test_3d_visualization():
    print("🎯 Testing Improved 3D Visualization")
    print("=" * 50)
    
    # Test different automotive parts
    test_parts = [
        "brake rotor with cooling vanes",
        "engine piston with rings", 
        "alternator with cooling fins",
        "spark plug ceramic insulator",
        "radiator with fins",
        "oil filter canister"
    ]
    
    api_url = "http://127.0.0.1:5001/api/analyze"
    
    for part_text in test_parts:
        print(f"\n🔍 Testing: {part_text}")
        
        # Analyze the part
        response = requests.post(api_url, json={
            "type": "nlp",
            "text": part_text
        })
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success') and result.get('detections'):
                detection = result['detections'][0]
                print(f"✅ Detected: {detection['class']} (confidence: {detection['confidence']:.2f})")
                print(f"   Knowledge: {detection.get('knowledge', {}).get('description', 'N/A')[:60]}...")
            else:
                print(f"❌ No detection for: {part_text}")
        else:
            print(f"❌ API error: {response.status_code}")
    
    print(f"\n🎨 3D Visualization Features:")
    print("  • Detailed brake rotor with cooling vanes and mounting holes")
    print("  • Realistic piston with compression rings and connecting rod")
    print("  • Alternator with housing, cooling fins, and pulley")
    print("  • Spark plug with ceramic insulator and electrodes")
    print("  • Radiator with cooling fins and side tanks")
    print("  • Oil filter with canister and mounting thread")
    print("  • Interactive mouse controls (drag to rotate, scroll to zoom)")
    print("  • Gentle rotation animation")
    print("  • Enhanced lighting with shadows and rim lighting")
    
    print(f"\n📋 How to Test:")
    print("1. Go to the NLP tab")
    print("2. Type any of the above part descriptions")
    print("3. Click 'Analyze Input'")
    print("4. Click 'Generate 3D Model' on detected parts")
    print("5. See detailed 3D models in the viewer")
    print("6. Try the FreeCAD buttons for code generation")

if __name__ == "__main__":
    test_3d_visualization()
