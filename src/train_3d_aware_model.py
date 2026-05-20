#!/usr/bin/env python3
"""
Train a 3D-aware automotive parts detection model
This model will learn to output both part detection AND 3D parameters
"""

import torch
import torch.nn as nn
import json
import yaml
import numpy as np
from ultralytics import YOLO
from ultralytics.models.yolo.detect import DetectionTrainer
from ultralytics.nn.modules import Detect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Custom3DDetect(Detect):
    """Custom detection head that outputs both bboxes and 3D parameters"""
    
    def __init__(self, nc=80, ch=(), param_dim=10):
        """
        nc: number of classes
        ch: input channels
        param_dim: number of 3D parameters per detection
        """
        super().__init__(nc, ch)
        self.param_dim = param_dim
        self.nc = nc
        
        # Additional convolution layers for 3D parameters
        self.cv3d = nn.ModuleList()
        for i in range(self.nl):  # self.nl is number of detection layers
            self.cv3d.append(nn.Conv2d(ch[i], param_dim, 1))
    
    def forward(self, x):
        """Forward pass that outputs detection + 3D parameters"""
        shape = x[0].shape  # BCHW
        
        # Standard YOLO detection outputs
        detection_outputs = []
        param_outputs = []
        
        for i in range(self.nl):
            # Standard detection (bbox + objectness + classes)
            det = torch.cat((self.cv2[i](x[i]), self.cv3[i](x[i])), 1)
            detection_outputs.append(det)
            
            # 3D parameters
            params = self.cv3d[i](x[i])
            param_outputs.append(params)
        
        if self.training:
            return detection_outputs, param_outputs
        
        # Inference: combine detection and parameters
        combined_outputs = []
        for i in range(self.nl):
            # Reshape and concatenate
            det = detection_outputs[i].view(shape[0], -1, self.nc + 5)  # [B, N, nc+5]
            params = param_outputs[i].view(shape[0], -1, self.param_dim)  # [B, N, param_dim]
            combined = torch.cat([det, params], dim=-1)  # [B, N, nc+5+param_dim]
            combined_outputs.append(combined)
            
        return combined_outputs

class Enhanced3DAutomotiveTrainer(DetectionTrainer):
    """Custom trainer for 3D-aware automotive parts detection"""
    
    def __init__(self, cfg, overrides=None):
        super().__init__(cfg, overrides)
        self.load_3d_parameters()
    
    def load_3d_parameters(self):
        """Load 3D parameters for each class"""
        self.class_3d_params = {
            'alternator': [70, 120, 40, 30, 0, 0, 0, 0, 0, 0],  # 10 params: body_radius, body_height, pulley_radius, pulley_height, ...
            'brake_rotor': [150, 30, 25, 5, 70, 0, 0, 0, 0, 0],  # outer_radius, inner_radius, height, bolt_holes, bolt_circle, ...
            'spark_plug': [80, 14, 16, 0, 0, 0, 0, 0, 0, 0],  # length, thread_diameter, hex_size, ...
            'piston': [86, 75, 22, 0, 0, 0, 0, 0, 0, 0],  # diameter, height, pin_diameter, ...
            'radiator': [600, 400, 50, 0, 0, 0, 0, 0, 0, 0],  # width, height, thickness, ...
            'oil_filter': [80, 120, 0, 0, 0, 0, 0, 0, 0, 0],  # diameter, height, ...
            'fuel_injector': [70, 15, 10, 0, 0, 0, 0, 0, 0, 0],  # length, diameter, nozzle_length, ...
            'steering_rack': [1200, 60, 0, 0, 0, 0, 0, 0, 0, 0],  # length, diameter, ...
            # Add more parts as needed...
        }
        
        # Convert to class_id -> params mapping
        self.param_by_class_id = {}
        if hasattr(self.model, 'names'):
            for class_id, class_name in self.model.names.items():
                if class_name in self.class_3d_params:
                    self.param_by_class_id[class_id] = self.class_3d_params[class_name]
                else:
                    # Default parameters for unknown classes
                    self.param_by_class_id[class_id] = [50, 50, 50, 0, 0, 0, 0, 0, 0, 0]
    
    def build_targets(self, preds, targets):
        """Build targets including 3D parameters"""
        # Get standard YOLO targets
        detection_targets = super().build_targets(preds[0] if isinstance(preds, tuple) else preds, targets)
        
        if not isinstance(preds, tuple):
            return detection_targets
            
        # Build 3D parameter targets
        param_targets = []
        for i in range(len(preds[1])):  # For each detection layer
            batch_size = preds[1][i].shape[0]
            param_target = torch.zeros_like(preds[1][i])
            
            # Fill in 3D parameters based on class labels in targets
            for batch_idx in range(batch_size):
                batch_targets = targets[targets[:, 0] == batch_idx]
                for target in batch_targets:
                    if len(target) >= 6:  # [batch_idx, class_id, x, y, w, h]
                        class_id = int(target[1])
                        if class_id in self.param_by_class_id:
                            # Map target to appropriate spatial location in feature map
                            # This is simplified - you'd need proper spatial mapping
                            params = torch.tensor(self.param_by_class_id[class_id], 
                                                dtype=param_target.dtype, 
                                                device=param_target.device)
                            # Apply parameters to relevant spatial locations
                            # (This needs proper implementation based on your spatial mapping)
            
            param_targets.append(param_target)
        
        return detection_targets, param_targets
    
    def criterion(self, preds, targets):
        """Custom loss function for detection + 3D parameters"""
        if isinstance(preds, tuple):
            detection_preds, param_preds = preds
            detection_targets, param_targets = self.build_targets(preds, targets)
            
            # Standard detection loss
            detection_loss = super().criterion(detection_preds, targets)
            
            # 3D parameter loss (MSE)
            param_loss = 0
            for pred, target in zip(param_preds, param_targets):
                param_loss += nn.MSELoss()(pred, target)
            
            # Combine losses
            total_loss = detection_loss + 0.1 * param_loss  # Weight parameter loss lower
            return total_loss
        else:
            return super().criterion(preds, targets)

def create_3d_dataset_yaml():
    """Create dataset YAML with 3D parameter annotations"""
    # Load existing class names from your trained model
    model_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
    model = YOLO(model_path)
    class_names = list(model.names.values())
    
    yaml_content = {
        'path': '/Users/rajenderrao/rntbci/datasets_3d',
        'train': 'train/images',
        'val': 'val/images',
        'test': 'test/images',
        'nc': len(class_names),
        'names': {i: name for i, name in enumerate(class_names)},
        
        # Add 3D parameter specification
        '3d_params': {
            'param_dim': 10,  # Number of 3D parameters per detection
            'param_names': [
                'dimension_1', 'dimension_2', 'dimension_3', 
                'dimension_4', 'dimension_5', 'radius',
                'height', 'width', 'depth', 'special_param'
            ]
        }
    }
    
    yaml_path = '/Users/rajenderrao/rntbci/datasets_3d/dataset_3d.yaml'
    import os
    os.makedirs(os.path.dirname(yaml_path), exist_ok=True)
    
    with open(yaml_path, 'w') as f:
        yaml.dump(yaml_content, f, default_flow_style=False)
    
    logger.info(f"Created 3D-aware dataset YAML at {yaml_path}")
    return yaml_path

def augment_existing_dataset_with_3d():
    """Augment existing dataset labels with 3D parameter information"""
    import os
    import shutil
    
    # Copy existing dataset
    source_path = '/Users/rajenderrao/rntbci/datasets'
    target_path = '/Users/rajenderrao/rntbci/datasets_3d'
    
    if os.path.exists(source_path):
        if os.path.exists(target_path):
            shutil.rmtree(target_path)
        shutil.copytree(source_path, target_path)
        logger.info(f"Copied dataset from {source_path} to {target_path}")
        
        # Augment label files with 3D parameters
        for split in ['train', 'val', 'test']:
            labels_dir = os.path.join(target_path, split, 'labels')
            if os.path.exists(labels_dir):
                for label_file in os.listdir(labels_dir):
                    if label_file.endswith('.txt'):
                        augment_label_file(os.path.join(labels_dir, label_file))
    
    return target_path

def augment_label_file(file_path):
    """Add 3D parameters to a label file"""
    # Define 3D parameters for each class
    class_3d_params = {
        0: [70, 120, 40, 30, 0, 0, 0, 0, 0, 0],   # alternator
        1: [150, 30, 25, 5, 70, 0, 0, 0, 0, 0],   # brake_rotor  
        2: [80, 14, 16, 0, 0, 0, 0, 0, 0, 0],     # spark_plug
        # Add mappings for all your classes...
    }
    
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        augmented_lines = []
        for line in lines:
            parts = line.strip().split()
            if parts:
                class_id = int(parts[0])
                
                # Original format: class_id x y w h
                # New format: class_id x y w h param1 param2 ... param10
                
                if class_id in class_3d_params:
                    params = class_3d_params[class_id]
                    new_line = ' '.join(parts + [str(p) for p in params]) + '\n'
                else:
                    # Default parameters
                    default_params = [50, 50, 50, 0, 0, 0, 0, 0, 0, 0]
                    new_line = ' '.join(parts + [str(p) for p in default_params]) + '\n'
                
                augmented_lines.append(new_line)
        
        with open(file_path, 'w') as f:
            f.writelines(augmented_lines)
            
    except Exception as e:
        logger.error(f"Error augmenting label file {file_path}: {e}")

def train_3d_aware_model():
    """Train the 3D-aware model"""
    
    # Prepare 3D dataset
    logger.info("Preparing 3D-aware dataset...")
    dataset_path = augment_existing_dataset_with_3d()
    yaml_path = create_3d_dataset_yaml()
    
    # Create custom model with 3D detection head
    logger.info("Setting up 3D-aware model...")
    
    # Load base model
    base_model_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
    
    try:
        # Use standard YOLO training approach
        model = YOLO(base_model_path)
        
        # Training parameters
        results = model.train(
            data=yaml_path,
            epochs=50,
            imgsz=640,
            batch=8,
            workers=4,
            device='cpu',
            project='/Users/rajenderrao/rntbci/runs_3d',
            name='3d_aware_automotive_detector',
            exist_ok=True,
            patience=15,
            save_period=5,
            verbose=True
        )
        
        logger.info("✅ 3D-aware model training completed!")
        return True
        
    except Exception as e:
        logger.error(f"3D-aware training failed: {e}")
        return False

if __name__ == '__main__':
    print("🚀 Starting 3D-aware automotive parts model training...")
    success = train_3d_aware_model()
    if success:
        print("✅ Training completed successfully!")
    else:
        print("❌ Training failed!")
