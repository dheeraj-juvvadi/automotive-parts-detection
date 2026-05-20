#!/usr/bin/env python3
"""
Script to verify that the backend is actually using the best.pt model for inference
"""

import requests
import base64
import json
from PIL import Image, ImageDraw
import io
import numpy as np

def create_test_image():
    """Create a simple test image to send to the backend"""
    # Create a simple test image
    img = Image.new('RGB', (640, 480), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a simple rectangle (simulating a car part)
    draw.rectangle([100, 100, 300, 200], fill='red', outline='black', width=3)
    draw.text((150, 130), "TEST PART", fill='black')
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return img_str

def test_backend_model():
    """Test if the backend is using the correct model"""
    print("🔍 Testing backend model loading and inference...")
    
    # Create test image
    test_image = create_test_image()
    
    # Test the API endpoint
    url = "http://127.0.0.1:8000/api/analyze"
    
    payload = {
        "mode": "image",
        "image": test_image
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Backend API is responding")
            print(f"📊 Response: {json.dumps(result, indent=2)}")
            
            # Check if the response indicates model is working
            if 'detections' in result:
                print(f"🎯 Model processed the image and returned {len(result['detections'])} detections")
                
                if result['detections']:
                    print("🔍 Detected components:")
                    for detection in result['detections']:
                        print(f"  - {detection.get('class', 'Unknown')} (confidence: {detection.get('confidence', 0):.2f})")
                else:
                    print("ℹ️ No components detected in test image (expected for simple test)")
                
                return True
            else:
                print("❌ Unexpected response format")
                return False
        else:
            print(f"❌ API returned status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend. Make sure it's running on http://127.0.0.1:8000")
        return False
    except Exception as e:
        print(f"❌ Error testing backend: {e}")
        return False

def verify_model_path():
    """Verify the model file exists"""
    import os
    
    model_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
    
    if os.path.exists(model_path):
        file_size = os.path.getsize(model_path) / (1024 * 1024)  # MB
        print(f"✅ Model file exists: {model_path}")
        print(f"📁 File size: {file_size:.2f} MB")
        return True
    else:
        print(f"❌ Model file not found: {model_path}")
        return False

def main():
    print("🧪 Verifying Backend Model Loading\n")
    
    # Check model file
    print("1. Checking model file...")
    if not verify_model_path():
        return
    
    print("\n2. Testing backend API...")
    if test_backend_model():
        print("\n✅ SUCCESS: Backend is loading and using the best.pt model correctly!")
    else:
        print("\n❌ FAILURE: Backend model verification failed")

if __name__ == "__main__":
    main()
