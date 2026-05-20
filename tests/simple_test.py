#!/usr/bin/env python3
"""
Simple test to verify YOLO detection with a basic automotive part image
"""

import os
import sys
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Add the current directory to the Python path
sys.path.append('/Users/rajenderrao/rntbci')

from app import AutomotiveAIBackend

def create_simple_test_image():
    """Create a simple test image with automotive part text"""
    # Create a white background image
    img = Image.new('RGB', (640, 480), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a font, fallback to default if not available
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 60)
    except:
        font = ImageFont.load_default()
    
    # Draw some automotive part text
    text = "BRAKE ROTOR\nPISTON\nENGINE"
    draw.text((50, 150), text, fill='black', font=font)
    
    # Add some geometric shapes to simulate parts
    # Rectangle for brake rotor
    draw.rectangle([400, 100, 580, 280], outline='black', width=3)
    draw.ellipse([420, 120, 560, 260], outline='red', width=2)
    
    # Circle for piston
    draw.ellipse([50, 350, 150, 450], outline='blue', width=3)
    
    # Save the image
    test_path = '/Users/rajenderrao/rntbci/simple_automotive_test.jpg'
    img.save(test_path)
    
    # Convert to base64
    buffer = BytesIO()
    img.save(buffer, format='JPEG')
    image_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    return image_b64, test_path

def test_simple_detection():
    """Test with a simple automotive part image"""
    print("=== Simple Detection Test ===")
    
    try:
        # Create backend instance
        backend = AutomotiveAIBackend()
        print(f"✅ Backend initialized")
        print(f"📊 Model classes: {len(backend.class_names)}")
        
        # Create test image
        image_b64, image_path = create_simple_test_image()
        print(f"✅ Created test image: {image_path}")
        
        # Test image detection
        print("\n--- Testing Image Detection ---")
        result = backend.detect_components(image_b64)
        print(f"Success: {result.get('success', False)}")
        print(f"Detections: {len(result.get('detections', []))}")
        
        if result.get('detections'):
            print("Detected parts:")
            for det in result['detections']:
                print(f"  - {det['class_name']} (conf: {det['confidence']:.3f})")
        else:
            print("❌ No parts detected in image")
        
        # Test NLP detection
        print("\n--- Testing NLP Detection ---")
        test_text = "I need a brake rotor and engine piston for my car repair"
        nlp_result = backend.analyze_text_for_parts(test_text)
        print(f"NLP Success: {nlp_result.get('success', False)}")
        print(f"NLP Detections: {len(nlp_result.get('detections', []))}")
        
        if nlp_result.get('detections'):
            print("NLP detected parts:")
            for det in nlp_result['detections']:
                class_name = det.get('class', det.get('class_name', 'unknown'))
                print(f"  - {class_name} (conf: {det['confidence']:.3f})")
        else:
            print("❌ No parts detected in text")
        
        # Test combined analysis
        print("\n--- Testing Combined Analysis ---")
        combined_result = backend.analyze_combined_input(
            image_data=image_b64,
            text_data=test_text
        )
        print(f"Combined Success: {combined_result.get('success', False)}")
        print(f"Combined Detections: {len(combined_result.get('detections', []))}")
        
        if combined_result.get('detections'):
            print("Combined detected parts:")
            for det in combined_result['detections']:
                class_name = det.get('class', det.get('class_name', 'unknown'))
                source = det.get('source', 'unknown')
                print(f"  - {class_name} (conf: {det['confidence']:.3f}) [{source}]")
        
        # Summary
        print(f"\n=== Test Summary ===")
        print(f"Image detections: {len(result.get('detections', []))}")
        print(f"NLP detections: {len(nlp_result.get('detections', []))}")
        print(f"Combined detections: {len(combined_result.get('detections', []))}")
        
        # If no detections at all, try very low confidence
        if (len(result.get('detections', [])) == 0 and 
            len(nlp_result.get('detections', [])) == 0):
            print("\n--- Testing with Ultra-Low Confidence ---")
            from ultralytics import YOLO
            model = YOLO('/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/weights/best.pt')
            ultra_low_results = model(image_path, conf=0.01, verbose=False)
            
            if ultra_low_results[0].boxes is not None:
                boxes = ultra_low_results[0].boxes
                print(f"Ultra-low confidence detections: {len(boxes)}")
                for i, box in enumerate(boxes[:5]):  # Show first 5
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = backend.class_names[cls_id] if cls_id < len(backend.class_names) else f"class_{cls_id}"
                    print(f"  {i+1}. {class_name} (conf: {conf:.4f})")
            else:
                print("❌ Still no detections with ultra-low confidence")
        
    except Exception as e:
        print(f"❌ Error in test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_detection()
