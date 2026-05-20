#!/usr/bin/env python3
"""
Test script to verify YOLO detection is working with automotive parts
"""

import os
import sys
import requests
import base64
from io import BytesIO
from PIL import Image
import numpy as np

# Add the current directory to the Python path
sys.path.append('/Users/rajenderrao/rntbci')

from app import AutomotiveAIBackend

def download_test_image():
    """Download a test automotive part image"""
    # Use a sample automotive part image URL
    test_urls = [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Brake_disc.jpg/640px-Brake_disc.jpg",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/Car_engine_piston.jpg/640px-Car_engine_piston.jpg"
    ]
    
    for i, url in enumerate(test_urls):
        try:
            print(f"Downloading test image {i+1}: {url}")
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                image = Image.open(BytesIO(response.content))
                # Convert to RGB if needed
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # Save locally for testing
                test_path = f'/Users/rajenderrao/rntbci/test_image_{i+1}.jpg'
                image.save(test_path)
                print(f"Saved test image to: {test_path}")
                
                # Return as base64 for API testing
                buffer = BytesIO()
                image.save(buffer, format='JPEG')
                image_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
                return image_b64, test_path
                
        except Exception as e:
            print(f"Failed to download {url}: {e}")
            continue
    
    return None, None

def test_local_detection():
    """Test detection using the local YOLOComponentDetector"""
    print("\n=== Testing Local YOLO Detection ===")
    
    try:
        # Initialize detector
        detector = AutomotiveAIBackend()
        print(f"Detector initialized successfully")
        print(f"Model loaded: {detector.yolo_model}")
        print(f"Class names: {len(detector.class_names)} classes")
        print(f"First few classes: {detector.class_names[:5]}")
        
        # Download test image
        image_b64, image_path = download_test_image()
        if not image_b64:
            print("Failed to download test image, trying with a simple colored rectangle")
            # Create a simple test image
            test_img = Image.new('RGB', (640, 480), color='red')
            buffer = BytesIO()
            test_img.save(buffer, format='JPEG')
            image_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            image_path = '/Users/rajenderrao/rntbci/simple_test.jpg'
            test_img.save(image_path)
        
        # Test detection
        print(f"\nTesting detection on image...")
        result = detector.detect_components(image_b64)
        
        print(f"Detection result:")
        print(f"  Success: {result.get('success', False)}")
        print(f"  Total detections: {len(result.get('detections', []))}")
        print(f"  Model info: {result.get('model_info', {})}")
        
        if result.get('detections'):
            print("\nDetected components:")
            for i, det in enumerate(result['detections']):
                print(f"  {i+1}. {det['class_name']} (confidence: {det['confidence']:.3f})")
        else:
            print("\nNo components detected")
            print("This could mean:")
            print("1. The test image doesn't contain automotive parts")
            print("2. The model needs different preprocessing")
            print("3. The confidence threshold is too high")
        
        # Test with even lower confidence
        if not result.get('detections'):
            print("\nTrying with very low confidence threshold (0.1)...")
            # Temporarily modify the model call
            from ultralytics import YOLO
            model = YOLO('/Users/rajenderrao/Downloads/content/Colab_Rntbci/yolo_models/mechanical_part_detector6/weights/best.pt')
            
            # Load the test image directly
            if image_path and os.path.exists(image_path):
                low_conf_results = model(image_path, conf=0.1, iou=0.6, verbose=True)
                if low_conf_results[0].boxes is not None:
                    print(f"Low confidence detections: {len(low_conf_results[0].boxes)}")
                else:
                    print("Still no detections with very low confidence")
            
    except Exception as e:
        print(f"Error in local detection test: {e}")
        import traceback
        traceback.print_exc()

def test_api_detection():
    """Test detection using the Flask API"""
    print("\n=== Testing API Detection ===")
    
    try:
        # Download test image
        image_b64, image_path = download_test_image()
        if not image_b64:
            print("Failed to download test image for API test")
            return
        
        # Test API endpoint
        api_url = "http://127.0.0.1:5001/analyze"
        data = {
            'image': image_b64,
            'mode': 'image'
        }
        
        print(f"Sending request to {api_url}")
        response = requests.post(api_url, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"API response:")
            print(f"  Success: {result.get('success', False)}")
            print(f"  Total detections: {len(result.get('detections', []))}")
            
            if result.get('detections'):
                print("\nAPI detected components:")
                for i, det in enumerate(result['detections']):
                    print(f"  {i+1}. {det['class_name']} (confidence: {det['confidence']:.3f})")
            else:
                print("\nNo components detected via API")
        else:
            print(f"API request failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"Error in API detection test: {e}")

if __name__ == "__main__":
    print("YOLO Detection Test Script")
    print("=" * 50)
    
    # Test local detection first
    test_local_detection()
    
    # Test API detection if server is running
    print("\n" + "=" * 50)
    try:
        # Check if server is running
        response = requests.get("http://127.0.0.1:5001/", timeout=5)
        if response.status_code == 200:
            test_api_detection()
        else:
            print("Flask server not running. Start it with: python app.py")
    except:
        print("Flask server not running. Start it with: python app.py")
