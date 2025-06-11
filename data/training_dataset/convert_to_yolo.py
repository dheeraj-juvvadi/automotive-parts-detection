#!/usr/bin/env python3
"""
Convert CSV dataset to YOLO format for training
Creates .txt label files that YOLO can use
"""
import pandas as pd
import os
from pathlib import Path

def convert_csv_to_yolo_labels():
    """Convert master CSV to YOLO format labels"""
    
    # Class mapping for automotive components
    class_mapping = {
        'mounting_bracket': 0,
        'housing_component': 1, 
        'clip_assembly': 2,
        'support_bracket': 3
    }
    
    # Read master dataset
    df = pd.read_csv('master_dataset.csv')
    print(f"Loading {len(df)} samples from master dataset")
    
    # Create YOLO labels directory
    yolo_labels_dir = Path('../yolo_labels')
    yolo_labels_dir.mkdir(exist_ok=True)
    
    converted_count = 0
    
    for _, row in df.iterrows():
        # Get image dimensions (assuming standard size, adjust if needed)
        img_width = 800  # You may need to get actual image dimensions
        img_height = 600
        
        # Convert to YOLO format (normalized 0-1)
        center_x = (row['bbox_x1'] + row['bbox_x2']) / 2 / img_width
        center_y = (row['bbox_y1'] + row['bbox_y2']) / 2 / img_height
        width = row['bbox_width'] / img_width
        height = row['bbox_height'] / img_height
        
        # Get class ID
        class_id = class_mapping.get(row['component_type'], 0)
        
        # Create YOLO label file
        label_filename = row['image_filename'].replace('.jpg', '.txt')
        label_path = yolo_labels_dir / label_filename
        
        # Write YOLO format: class_id center_x center_y width height
        with open(label_path, 'w') as f:
            f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}\n")
        
        converted_count += 1
        
        if converted_count % 500 == 0:
            print(f"Converted {converted_count} labels...")
    
    print(f"✅ Converted {converted_count} CSV entries to YOLO format")
    print(f"📁 YOLO labels saved to: {yolo_labels_dir}")
    
    # Create classes.txt for YOLO
    with open(yolo_labels_dir / 'classes.txt', 'w') as f:
        for class_name in sorted(class_mapping.keys(), key=lambda x: class_mapping[x]):
            f.write(f"{class_name}\n")
    
    print(f"📝 Class mapping saved to classes.txt")
    return converted_count

if __name__ == "__main__":
    os.chdir('/Users/rajenderrao/rntbci/data/training_dataset/labels')
    convert_csv_to_yolo_labels()
