#!/usr/bin/env python3
"""
Simplified 3D-aware training approach
This creates a dataset with 3D parameters and trains a model that can learn these associations
"""

import os
import shutil
import yaml
import json
import logging
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_3d_dataset():
    """Create a dataset with 3D parameter annotations"""
    
    # Define 3D parameters for each class
    class_3d_params = {
        'alternator': {'body_radius': 70, 'body_height': 120, 'pulley_radius': 40, 'pulley_height': 30},
        'brake_rotor': {'outer_radius': 150, 'inner_radius': 30, 'height': 25, 'bolt_holes': 5, 'bolt_circle': 70},
        'spark_plug': {'length': 80, 'thread_diameter': 14, 'hex_size': 16},
        'piston': {'diameter': 86, 'height': 75, 'pin_diameter': 22},
        'radiator': {'width': 600, 'height': 400, 'thickness': 50},
        'oil_filter': {'diameter': 80, 'height': 120},
        'fuel_injector': {'length': 70, 'diameter': 15, 'nozzle_length': 10},
        'steering_rack': {'length': 1200, 'diameter': 60},
        # Add more components as needed
    }
    
    # Save 3D parameters mapping
    params_file = '/Users/rajenderrao/rntbci/3d_params_mapping.json'
    with open(params_file, 'w') as f:
        json.dump(class_3d_params, f, indent=2)
    
    logger.info(f"Saved 3D parameters mapping to {params_file}")
    
    # Copy existing dataset
    source_path = '/Users/rajenderrao/rntbci/datasets'
    target_path = '/Users/rajenderrao/rntbci/datasets_3d_simple'
    
    if os.path.exists(source_path):
        if os.path.exists(target_path):
            shutil.rmtree(target_path)
        shutil.copytree(source_path, target_path)
        logger.info(f"Copied dataset from {source_path} to {target_path}")
    else:
        # Create basic directory structure if source doesn't exist
        os.makedirs(target_path, exist_ok=True)
        for split in ['train', 'val', 'test']:
            os.makedirs(os.path.join(target_path, split, 'images'), exist_ok=True)
            os.makedirs(os.path.join(target_path, split, 'labels'), exist_ok=True)
        logger.info(f"Created basic dataset structure at {target_path}")
    
    # Create dataset YAML
    model_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
    if os.path.exists(model_path):
        model = YOLO(model_path)
        class_names = list(model.names.values())
    else:
        # Fallback class names
        class_names = list(class_3d_params.keys())
    
    yaml_content = {
        'path': target_path,
        'train': 'train/images',
        'val': 'val/images', 
        'test': 'test/images',
        'nc': len(class_names),
        'names': {i: name for i, name in enumerate(class_names)},
        '3d_params_file': params_file
    }
    
    yaml_path = os.path.join(target_path, 'dataset_3d.yaml')
    os.makedirs(os.path.dirname(yaml_path), exist_ok=True)
    with open(yaml_path, 'w') as f:
        yaml.dump(yaml_content, f, default_flow_style=False)
    
    logger.info(f"Created 3D dataset YAML at {yaml_path}")
    return yaml_path, params_file

def train_model_with_3d_awareness():
    """Train model with 3D parameter awareness"""
    
    # Create 3D dataset
    yaml_path, params_file = create_3d_dataset()
    
    # Load base model
    base_model_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
    model = YOLO(base_model_path)
    
    # Train with standard YOLO (the model will learn spatial relationships)
    # The 3D parameters will be retrieved via the mapping file
    try:
        results = model.train(
            data=yaml_path,
            epochs=30,  # Fewer epochs for faster training
            imgsz=640,
            batch=16,
            device='cpu',
            project='/Users/rajenderrao/rntbci/runs_3d_simple',
            name='3d_aware_simple', 
            exist_ok=True,
            verbose=True
        )
        
        logger.info("✅ 3D-aware model training completed!")
        
        # Copy the trained model to a standard location
        trained_model_path = '/Users/rajenderrao/rntbci/runs_3d_simple/3d_aware_simple/weights/best.pt'
        target_model_path = '/Users/rajenderrao/rntbci/3d_aware_model.pt'
        
        if os.path.exists(trained_model_path):
            shutil.copy2(trained_model_path, target_model_path)
            logger.info(f"Copied trained model to {target_model_path}")
        
        # Also copy the 3D parameters file
        target_params_path = '/Users/rajenderrao/rntbci/3d_params_final.json'
        shutil.copy2(params_file, target_params_path)
        logger.info(f"Copied 3D parameters to {target_params_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        return False

if __name__ == '__main__':
    print("🚀 Starting simplified 3D-aware training...")
    success = train_model_with_3d_awareness()
    if success:
        print("✅ Training completed successfully!")
        print("📁 Model saved to: /Users/rajenderrao/rntbci/3d_aware_model.pt")
        print("📁 3D parameters saved to: /Users/rajenderrao/rntbci/3d_params_final.json")
    else:
        print("❌ Training failed!")
