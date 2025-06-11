#!/usr/bin/env python3
"""
Improved YOLO Detection with Non-Maximum Suppression
Handles multiple views/angles of the same object better
"""

import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import torch

class ImprovedAutomotiveDetector:
    def __init__(self, model_path='runs/detect/automotive_components/weights/best.pt'):
        self.model = YOLO(model_path)
        self.class_names = ['mounting_bracket', 'housing_component', 'clip_assembly', 'support_bracket']
        print(f"✅ Improved Detector initialized")
    
    def detect_with_nms(self, image_path, confidence=0.3, iou_threshold=0.5):
        """
        Detect with improved Non-Maximum Suppression to handle overlapping detections
        """
        print(f"🔍 Analyzing: {Path(image_path).name}")
        
        # Run inference with lower confidence to catch all possible detections
        results = self.model(image_path, conf=confidence, iou=iou_threshold, verbose=False)
        
        detections = []
        raw_detections = []
        
        if results[0].boxes is not None:
            boxes = results[0].boxes
            
            print(f"  📊 Raw detections found: {len(boxes)}")
            
            for i in range(len(boxes)):
                x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                conf = float(boxes.conf[i].cpu().numpy())
                cls_id = int(boxes.cls[i].cpu().numpy())
                
                raw_detection = {
                    'component_type': self.class_names[cls_id],
                    'confidence': round(conf, 3),
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)],
                    'area': int((x2 - x1) * (y2 - y1)),
                    'class_id': cls_id
                }
                raw_detections.append(raw_detection)
        
        # Group detections by class and analyze overlaps
        grouped_detections = {}
        for det in raw_detections:
            class_name = det['component_type']
            if class_name not in grouped_detections:
                grouped_detections[class_name] = []
            grouped_detections[class_name].append(det)
        
        # Process each class separately
        final_detections = []
        for class_name, class_detections in grouped_detections.items():
            if len(class_detections) == 1:
                # Single detection - keep it
                final_detections.extend(class_detections)
                print(f"  ✅ Single {class_name} detected: {class_detections[0]['confidence']:.3f} confidence")
            else:
                # Multiple detections - analyze if they're the same object
                processed = self.analyze_overlapping_detections(class_detections, class_name)
                final_detections.extend(processed)
        
        return final_detections, raw_detections
    
    def analyze_overlapping_detections(self, detections, class_name):
        """Analyze if multiple detections are of the same object"""
        if len(detections) <= 1:
            return detections
        
        print(f"  🔍 Analyzing {len(detections)} {class_name} detections for overlaps...")
        
        # Calculate IoU between all pairs
        overlaps = []
        for i in range(len(detections)):
            for j in range(i + 1, len(detections)):
                iou = self.calculate_iou(detections[i]['bbox'], detections[j]['bbox'])
                overlaps.append((i, j, iou, detections[i], detections[j]))
        
        # Find significant overlaps (IoU > 0.3 suggests same object)
        high_overlaps = [overlap for overlap in overlaps if overlap[2] > 0.3]
        
        if high_overlaps:
            print(f"    ⚠️  Found {len(high_overlaps)} overlapping detections (IoU > 0.3)")
            
            # Keep the detection with highest confidence
            best_detection = max(detections, key=lambda x: x['confidence'])
            
            # Check if areas are very different (might be different parts)
            areas = [det['area'] for det in detections]
            area_ratio = max(areas) / min(areas) if min(areas) > 0 else 1
            
            if area_ratio > 3:
                print(f"    📐 Large area difference (ratio: {area_ratio:.1f}) - might be different components")
                return detections  # Keep all if very different sizes
            else:
                print(f"    ✅ Likely same object from different angles - keeping best detection")
                return [best_detection]
        else:
            print(f"    ✅ No significant overlaps - keeping all {len(detections)} detections")
            return detections
    
    def calculate_iou(self, box1, box2):
        """Calculate Intersection over Union (IoU) between two bounding boxes"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def visualize_detections(self, image_path, detections, raw_detections, output_path='improved_detection.jpg'):
        """Create visualization showing both raw and processed detections"""
        img = cv2.imread(str(image_path))
        h, w = img.shape[:2]
        
        # Create side-by-side comparison
        comparison_img = np.zeros((h, w * 2, 3), dtype=np.uint8)
        comparison_img[:, :w] = img.copy()  # Original with raw detections
        comparison_img[:, w:] = img.copy()  # Original with processed detections
        
        colors = {
            'mounting_bracket': (0, 255, 0),    # Green
            'housing_component': (255, 0, 0),   # Blue  
            'clip_assembly': (0, 0, 255),       # Red
            'support_bracket': (255, 255, 0)    # Cyan
        }
        
        # Draw raw detections on left side
        for det in raw_detections:
            x1, y1, x2, y2 = det['bbox']
            color = colors.get(det['component_type'], (128, 128, 128))
            cv2.rectangle(comparison_img, (x1, y1), (x2, y2), color, 1)
            cv2.putText(comparison_img, f"{det['component_type'][:8]} {det['confidence']:.2f}", 
                       (x1, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        # Draw processed detections on right side
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            x1 += w  # Offset for right side
            x2 += w
            color = colors.get(det['component_type'], (128, 128, 128))
            cv2.rectangle(comparison_img, (x1, y1), (x2, y2), color, 2)
            cv2.putText(comparison_img, f"{det['component_type'][:8]} {det['confidence']:.2f}", 
                       (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Add labels
        cv2.putText(comparison_img, "RAW DETECTIONS", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(comparison_img, "PROCESSED DETECTIONS", (w + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        cv2.imwrite(output_path, comparison_img)
        print(f"  💾 Comparison saved: {output_path}")
        
        return output_path

def test_improved_detection():
    """Test the improved detection on the image"""
    print("🔧 Testing Improved Automotive Detection")
    print("=" * 50)
    
    detector = ImprovedAutomotiveDetector()
    
    # Test on the image
    image_path = 'image.png'
    if not Path(image_path).exists():
        # Try to find a test image
        test_images = list(Path('data/training_dataset/images').glob('*.jpg'))
        if test_images:
            image_path = test_images[0]
            print(f"📷 Using test image: {image_path.name}")
        else:
            print("❌ No test images found")
            return
    
    # Run improved detection
    detections, raw_detections = detector.detect_with_nms(image_path, confidence=0.3, iou_threshold=0.4)
    
    print(f"\n📊 Detection Results:")
    print(f"  Raw detections: {len(raw_detections)}")
    print(f"  Final detections: {len(detections)}")
    
    if detections:
        print(f"\n🎯 Final Results:")
        for i, det in enumerate(detections):
            print(f"  {i+1}. {det['component_type']}: {det['confidence']:.3f} confidence")
            print(f"     Area: {det['area']} pixels")
            print(f"     Center: ({det['center'][0]}, {det['center'][1]})")
    else:
        print("❌ No objects detected")
    
    # Create visualization
    if Path(image_path).exists():
        output_path = detector.visualize_detections(image_path, detections, raw_detections)
        print(f"\n👁️  Check the visualization: {output_path}")
    
    return detections, raw_detections

if __name__ == "__main__":
    test_improved_detection()
