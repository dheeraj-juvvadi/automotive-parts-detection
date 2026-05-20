#!/usr/bin/env python3
"""
Flask Backend for Automotive Components AI Assistant
Enhanced with NLP processing and FreeCAD 3D model generation
"""

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import os
import base64
import io
import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
import logging
import json
import tempfile
import subprocess
import re
from datetime import datetime
import yaml
import time

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

class AutomotiveAIBackend:
    def __init__(self):
        self.is_3d_aware = False  # Track if we're using 3D-aware model
        self.load_models()  # Load model first to get actual class names
        self.setup_knowledge_base()
        self.setup_nlp_keywords()
        self.freecad_available = self.check_freecad_availability()
        self.load_3d_parameters_from_file()  # Load learned 3D parameters
    
    def setup_nlp_keywords(self):
        """Setup intelligent NLP system for natural language part identification"""
        
        # Smart contextual patterns - what people actually say
        self.smart_patterns = {
            'alternator': {
                'symptoms': ['battery keeps dying', 'lights dimming', 'electrical problems', 'not charging', 'dashboard lights flickering'],
                'descriptions': ['generates electricity', 'charges battery', 'electrical component', 'belt driven', 'under hood'],
                'locations': ['engine bay', 'front of engine', 'connected to battery', 'pulley system'],
                'sounds': ['whining noise', 'grinding', 'bearing noise'],
                'keywords': ['alternator', 'generator', 'charging', 'electrical', 'voltage', 'amperage', 'dynamo']
            },
            
            'brake_rotor': {
                'symptoms': ['squealing when braking', 'grinding noise', 'vibration when stopping', 'pulsing brake pedal', 'poor braking'],
                'descriptions': ['disc shaped', 'metal disc', 'brake component', 'gets hot', 'behind wheel'],
                'locations': ['behind wheel', 'brake system', 'hub assembly'],
                'sounds': ['squealing', 'grinding', 'scraping'],
                'keywords': ['brake', 'rotor', 'disc', 'stopping', 'braking', 'friction', 'brake disc']
            },
            
            'spark_plug': {
                'symptoms': ['engine misfiring', 'rough idle', 'hard to start', 'poor acceleration', 'engine knocking'],
                'descriptions': ['ignites fuel', 'electrode', 'threaded component', 'small part', 'combustion'],
                'locations': ['cylinder head', 'engine top', 'under coil', 'spark plug well'],
                'sounds': ['misfiring', 'knocking', 'rough running'],
                'keywords': ['spark', 'plug', 'ignition', 'firing', 'electrode', 'combustion', 'misfire']
            },
            
            'radiator': {
                'symptoms': ['overheating', 'coolant leak', 'temperature gauge high', 'steam from hood', 'cooling issues'],
                'descriptions': ['cooling system', 'heat exchanger', 'aluminum fins', 'coolant flows through', 'front of car'],
                'locations': ['front of engine', 'behind grille', 'cooling system'],
                'sounds': ['boiling', 'bubbling', 'fan noise'],
                'keywords': ['radiator', 'cooling', 'coolant', 'temperature', 'heat exchanger', 'overheating']
            },
            
            'oil_filter': {
                'symptoms': ['dirty oil', 'engine noise', 'oil pressure low', 'oil change needed'],
                'descriptions': ['cylindrical', 'canister', 'filters oil', 'screws on', 'black container'],
                'locations': ['oil pan area', 'engine block', 'accessible from bottom'],
                'keywords': ['oil', 'filter', 'lubrication', 'filtration', 'engine oil', 'oil change', 'canister']
            },
            
            'fuel_injector': {
                'symptoms': ['poor fuel economy', 'rough idle', 'lack of power', 'engine hesitation', 'fuel smell'],
                'descriptions': ['sprays fuel', 'precision nozzle', 'electrical component', 'fuel delivery'],
                'locations': ['intake manifold', 'fuel rail', 'cylinder head'],
                'keywords': ['fuel', 'injector', 'injection', 'spray', 'fuel system', 'nozzle', 'mpfi']
            },
            
            'steering_rack': {
                'symptoms': ['hard to steer', 'steering wheel off center', 'power steering leak', 'clunking when turning'],
                'descriptions': ['converts steering input', 'hydraulic assist', 'rack and pinion', 'tie rods attached'],
                'locations': ['under dashboard', 'firewall area', 'steering system', 'connected to wheels'],
                'sounds': ['whining', 'groaning', 'clunking'],
                'keywords': ['steering', 'rack', 'pinion', 'power steering', 'tie rod', 'hydraulic']
            },
            
            'engine': {
                'symptoms': ['wont start', 'knocking', 'overheating', 'loss of power', 'oil leak', 'check engine light'],
                'descriptions': ['heart of car', 'combustion', 'pistons', 'block', 'powerplant', 'motor'],
                'locations': ['engine bay', 'under hood', 'center of car'],
                'sounds': ['knocking', 'ticking', 'grinding', 'rattling'],
                'keywords': ['engine', 'motor', 'block', 'powerplant', 'combustion', 'cylinders']
            },
            
            'transmission': {
                'symptoms': ['slipping gears', 'hard shifting', 'no reverse', 'whining in gear', 'fluid leak'],
                'descriptions': ['changes gears', 'automatic or manual', 'gear ratios', 'clutch system'],
                'locations': ['behind engine', 'under car', 'connected to engine'],
                'sounds': ['whining', 'grinding', 'clunking'],
                'keywords': ['transmission', 'gears', 'shifting', 'gearbox', 'automatic', 'manual', 'clutch']
            },
            
            'battery': {
                'symptoms': ['car wont start', 'slow cranking', 'dim lights', 'dead battery', 'jump start needed'],
                'descriptions': ['stores electricity', 'lead acid', 'terminals', 'rectangular box', '12 volt'],
                'locations': ['engine bay', 'trunk', 'under hood'],
                'keywords': ['battery', 'electrical', 'power', 'voltage', '12v', 'terminals', 'acid']
            },
            
            'starter_motor': {
                'symptoms': ['clicking when starting', 'engine wont crank', 'grinding when starting', 'intermittent starting'],
                'descriptions': ['cranks engine', 'electric motor', 'gear engagement', 'high torque'],
                'locations': ['lower engine', 'flywheel area', 'transmission bell housing'],
                'sounds': ['clicking', 'grinding', 'whirring'],
                'keywords': ['starter', 'starting', 'cranking', 'electric motor', 'solenoid']
            },
            
            'water_pump': {
                'symptoms': ['coolant leak', 'overheating', 'whining noise', 'steam', 'temperature rising'],
                'descriptions': ['circulates coolant', 'belt driven', 'impeller', 'pump housing'],
                'locations': ['front of engine', 'timing cover', 'cooling system'],
                'sounds': ['whining', 'grinding', 'squealing'],
                'keywords': ['water pump', 'coolant pump', 'circulation', 'cooling system', 'impeller']
            },
            
            'turbocharger': {
                'symptoms': ['loss of power', 'black smoke', 'oil in intercooler', 'whistling noise', 'boost leak'],
                'descriptions': ['forced induction', 'compresses air', 'turbine wheel', 'boost pressure'],
                'locations': ['exhaust manifold', 'intake system', 'intercooler'],
                'sounds': ['whistling', 'whooshing', 'grinding'],
                'keywords': ['turbo', 'turbocharger', 'boost', 'forced induction', 'compressor', 'turbine']
            }
        }
        
        # Add more parts with basic keywords for fallback
        self.basic_keywords = {
            'timing_belt': ['timing', 'belt', 'cam', 'synchronization', 'valve timing'],
            'timing_chain': ['timing', 'chain', 'cam', 'synchronization', 'valve timing'],
            'exhaust_pipe': ['exhaust', 'pipe', 'emissions', 'muffler', 'catalytic'],
            'air_filter': ['air', 'filter', 'intake', 'filtration', 'air cleaner'],
            'clutch': ['clutch', 'manual', 'engagement', 'pressure plate'],
            'wheel_bearing': ['wheel bearing', 'bearing', 'hub bearing', 'grinding wheel'],
            'wheel_hub': ['wheel hub', 'hub', 'hub assembly', 'rotor hub'],
            'suspension_arm': ['suspension', 'arm', 'control arm', 'wishbone'],
            'shock_absorber': ['shock', 'absorber', 'damper', 'strut'],
            'spring': ['spring', 'coil spring', 'suspension spring'],
            'camshaft': ['camshaft', 'cam', 'valve cam', 'overhead cam'],
            'crankshaft': ['crankshaft', 'crank', 'main shaft'],
            'piston': ['piston', 'cylinder', 'compression', 'combustion chamber']
        }
    
    def check_freecad_availability(self):
        """Check if FreeCAD is available for 3D model generation"""
        try:
            # Check if FreeCAD executable exists
            freecad_executable = '/Applications/FreeCAD.app/Contents/MacOS/FreeCAD'
            if not os.path.exists(freecad_executable):
                logger.warning("⚠️ FreeCAD executable not found. 3D model generation will use fallback methods")
                return False
            
            # Test FreeCAD execution with a simple script
            test_script = """
import FreeCAD
print("FreeCAD available")
"""
            
            test_script_path = "/tmp/test_freecad.py"
            with open(test_script_path, 'w') as f:
                f.write(test_script)
            
            # Try to execute FreeCAD
            try:
                process = subprocess.run(
                    [freecad_executable, '--console', test_script_path],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                # Clean up test script
                os.remove(test_script_path)
                
                if "FreeCAD available" in process.stdout or process.returncode == 0:
                    logger.info("✅ FreeCAD is available for 3D model generation")
                    return True
                else:
                    logger.warning(f"⚠️ FreeCAD test failed: {process.stderr}. 3D model generation will use fallback methods")
                    return False
                    
            except subprocess.TimeoutExpired:
                logger.warning("⚠️ FreeCAD test timed out. 3D model generation will use fallback methods")
                return False
            except Exception as e:
                logger.warning(f"⚠️ FreeCAD test error: {e}. 3D model generation will use fallback methods")
                return False
                
        except Exception as e:
            logger.warning(f"⚠️ FreeCAD availability check failed: {e}. 3D model generation will use fallback methods")
            return False
    
    def setup_proper_class_mapping(self):
        """Class names are now loaded directly from the trained model"""
        # This method is no longer needed as we get classes from the model
        # but kept for backward compatibility
        pass
    
    def load_models(self):
        """Load the 3D-aware YOLO model and get class names directly from it"""
        try:
            # Try to load 3D-aware model first
            model_3d_path = '/Users/rajenderrao/rntbci/runs_3d/3d_aware_automotive_detector/weights/best.pt'
            fallback_path = '/Users/rajenderrao/Downloads/content/Colab_RNTBCI/yolo_models/mechanical_part_detector6/best.pt'
            
            if os.path.exists(model_3d_path):
                self.yolo_model = YOLO(model_3d_path)
                self.is_3d_aware = True
                logger.info(f"✅ 3D-aware model loaded: {model_3d_path}")
            elif os.path.exists(fallback_path):
                self.yolo_model = YOLO(fallback_path)
                self.is_3d_aware = False
                logger.info(f"✅ Standard model loaded: {fallback_path}")
            else:
                self.model_loaded = False
                logger.error(f"❌ No trained model found")
                return
                
            # Get class names directly from the model
            if hasattr(self.yolo_model.model, 'names'):
                model_classes = self.yolo_model.model.names
                self.class_names = [model_classes[i] for i in range(len(model_classes))]
            elif hasattr(self.yolo_model, 'names'):
                model_classes = self.yolo_model.names
                self.class_names = [model_classes[i] for i in range(len(model_classes))]
            
            self.model_loaded = True
            logger.info(f"✅ Using {len(self.class_names)} classes from trained model")
            logger.info(f"✅ 3D-aware: {self.is_3d_aware}")
            logger.info(f"✅ Classes: {', '.join(self.class_names[:5])}...")
                
        except Exception as e:
            self.model_loaded = False
            logger.error(f"Error loading YOLO model: {e}")
    
    def setup_knowledge_base(self):
        """Setup comprehensive component knowledge base with 3D parameters"""
        self.component_knowledge = {
            'alternator': {
                'description': 'Generates electrical power to charge the battery and power electrical systems.',
                'materials': ['Copper windings', 'Steel', 'Aluminum'],
                'applications': ['Electrical charging', 'Power generation'],
                'color': '#F7931E',
                '3d_params': {'type': 'alternator', 'body_radius': 70, 'body_height': 120, 'pulley_radius': 40, 'pulley_height': 30}
            },
            'brake_rotor': {
                'description': 'Disc-shaped component that brake pads clamp onto to stop the vehicle.',
                'materials': ['Cast iron', 'Carbon composite', 'Steel'],
                'applications': ['Vehicle braking', 'Heat dissipation'],
                'color': '#EE4B2B',
                '3d_params': {'type': 'brake_rotor', 'outer_radius': 150, 'inner_radius': 30, 'height': 25, 'bolt_holes': 5, 'bolt_circle': 70}
            },
            'bracket': {
                'description': 'Support structure that holds components in place.',
                'materials': ['Steel', 'Aluminum', 'Cast iron'],
                'applications': ['Component mounting', 'Structural support'],
                'color': '#36454F',
                '3d_params': {'type': 'bracket', 'length': 100, 'width': 40, 'height': 50, 'thickness': 8}
            },
            'clip': {
                'description': 'Small fastening device for securing parts together.',
                'materials': ['Spring steel', 'Plastic', 'Metal'],
                'applications': ['Panel attachment', 'Wire retention'],
                'color': '#FFD700',
                '3d_params': {'type': 'clip', 'length': 20, 'width': 10, 'thickness': 1.5}
            },
            'engine_mount': {
                'description': 'Isolates engine vibrations from the vehicle chassis.',
                'materials': ['Rubber', 'Metal', 'Hydraulic fluid'],
                'applications': ['Vibration isolation', 'Engine support'],
                'color': '#8B4513',
                '3d_params': {'type': 'engine_mount', 'base_diameter': 100, 'height': 80, 'bolt_diameter': 12}
            },
            'fan_blade': {
                'description': 'Part of cooling fan that moves air across the radiator.',
                'materials': ['Plastic', 'Metal', 'Composite'],
                'applications': ['Engine cooling', 'Air circulation'],
                'color': '#40E0D0',
                '3d_params': {'type': 'fan_blade', 'num_blades': 7, 'fan_diameter': 400, 'blade_width': 60}
            },
            'fuel_injector': {
                'description': 'Precisely sprays fuel into engine cylinders.',
                'materials': ['Steel', 'Precision nozzles'],
                'applications': ['Fuel delivery', 'Combustion optimization'],
                'color': '#228B22',
                '3d_params': {'type': 'fuel_injector', 'length': 70, 'diameter': 15, 'nozzle_length': 10}
            },
            'fuel_tank': {
                'description': 'Stores fuel for the engine.',
                'materials': ['Steel', 'Plastic', 'Aluminum'],
                'applications': ['Fuel storage', 'Vapor containment'],
                'color': '#4169E1',
                '3d_params': {'type': 'fuel_tank', 'length': 800, 'width': 500, 'height': 250}
            },
            'gear_shaft': {
                'description': 'Rotating shaft that transmits power in the transmission.',
                'materials': ['Hardened steel', 'Alloy steel'],
                'applications': ['Power transmission', 'Speed conversion'],
                'color': '#2F4F4F',
                '3d_params': {'type': 'gear_shaft', 'length': 300, 'diameter': 30, 'gears': [{'pos': 50, 'd': 60}, {'pos': 150, 'd': 80}]}
            },
            'head_gasket': {
                'description': 'Seals the connection between engine block and cylinder head.',
                'materials': ['Metal', 'Composite', 'Rubber'],
                'applications': ['Combustion sealing', 'Coolant separation'],
                'color': '#DC143C',
                '3d_params': {'type': 'head_gasket', 'length': 400, 'width': 180, 'thickness': 1.5, 'bores': 4, 'bore_diameter': 90}
            },
            'oil_filter': {
                'description': 'Removes contaminants from engine oil.',
                'materials': ['Paper', 'Metal housing', 'Rubber seals'],
                'applications': ['Oil purification', 'Engine protection'],
                'color': '#FF8C00',
                '3d_params': {'type': 'oil_filter', 'diameter': 80, 'height': 120}
            },
            'piston': {
                'description': 'Moves up and down in cylinder to compress fuel mixture.',
                'materials': ['Aluminum alloy', 'Cast iron'],
                'applications': ['Compression', 'Power transmission'],
                'color': '#C0C0C0',
                '3d_params': {'type': 'piston', 'diameter': 86, 'height': 75, 'pin_diameter': 22}
            },
            'radiator': {
                'description': 'Heat exchanger that cools engine coolant.',
                'materials': ['Aluminum', 'Copper', 'Plastic'],
                'applications': ['Engine cooling', 'Heat dissipation'],
                'color': '#40E0D0',
                '3d_params': {'type': 'radiator', 'width': 600, 'height': 400, 'thickness': 50}
            },
            'spark_plug': {
                'description': 'Ignites the air/fuel mixture in cylinders.',
                'materials': ['Ceramic', 'Metal electrodes'],
                'applications': ['Ignition', 'Combustion initiation'],
                'color': '#0066CC',
                '3d_params': {'type': 'spark_plug', 'length': 80, 'thread_diameter': 14, 'hex_size': 16}
            },
            'starter_motor': {
                'description': 'Electric motor that starts the engine.',
                'materials': ['Copper', 'Steel', 'Magnets'],
                'applications': ['Engine starting', 'Initial rotation'],
                'color': '#800080',
                '3d_params': {'type': 'starter_motor', 'length': 200, 'diameter': 90}
            },
            'suspension_arm': {
                'description': 'Connects wheel assembly to vehicle frame.',
                'materials': ['Steel', 'Aluminum', 'Bushings'],
                'applications': ['Wheel positioning', 'Load bearing'],
                'color': '#008B8B',
                '3d_params': {'type': 'suspension_arm', 'length': 450, 'width': 80, 'height': 50}
            },
            'thermostat': {
                'description': 'Regulates coolant flow to maintain engine temperature.',
                'materials': ['Metal', 'Wax element', 'Spring'],
                'applications': ['Temperature control', 'Coolant regulation'],
                'color': '#FF6347',
                '3d_params': {'type': 'thermostat', 'diameter': 54, 'height': 40}
            },
            'timing_belt': {
                'description': 'Synchronizes crankshaft and camshaft rotation.',
                'materials': ['Rubber', 'Fiber reinforcement'],
                'applications': ['Valve timing', 'Engine synchronization'],
                'color': '#000000',
                '3d_params': {'type': 'timing_belt', 'length': 1200, 'width': 25, 'teeth': 140}
            },
            'turbocharger': {
                'description': 'Increases engine power by forcing more air into cylinders.',
                'materials': ['Steel', 'Cast iron', 'Aluminum'],
                'applications': ['Power enhancement', 'Forced induction'],
                'color': '#FF1493',
                '3d_params': {'type': 'turbocharger', 'turbine_diameter': 60, 'compressor_diameter': 65, 'length': 220}
            },
            'valve_cover': {
                'description': 'Protects valve train components from contamination.',
                'materials': ['Aluminum', 'Plastic', 'Steel'],
                'applications': ['Component protection', 'Oil containment'],
                'color': '#9932CC',
                '3d_params': {'type': 'valve_cover', 'length': 500, 'width': 200, 'height': 80}
            },
            'water_pump': {
                'description': 'Circulates coolant through the engine cooling system.',
                'materials': ['Cast iron', 'Aluminum', 'Impeller'],
                'applications': ['Coolant circulation', 'Engine cooling'],
                'color': '#1E90FF',
                '3d_params': {'type': 'water_pump', 'body_diameter': 120, 'pulley_diameter': 80, 'height': 110}
            },
            'wheel_hub': {
                'description': 'Central mounting point for the wheel.',
                'materials': ['Steel', 'Cast iron', 'Aluminum'],
                'applications': ['Wheel mounting', 'Bearing support'],
                'color': '#708090',
                '3d_params': {'type': 'wheel_hub', 'flange_diameter': 140, 'height': 90, 'studs': 5}
            },
            'exhaust_pipe': {
                'description': 'Carries exhaust gases away from the engine.',
                'materials': ['Stainless steel', 'Aluminized steel'],
                'applications': ['Exhaust routing', 'Emission control'],
                'color': '#A9A9A9',
                '3d_params': {'type': 'exhaust_pipe', 'length': 1500, 'diameter': 60, 'bends': [{'angle': 45, 'pos': 500}, {'angle': -30, 'pos': 1000}]}
            },
            'camshaft': {
                'description': 'Controls opening and closing of intake/exhaust valves.',
                'materials': ['Steel', 'Cast iron'],
                'applications': ['Valve operation', 'Timing control'],
                'color': '#556B2F',
                '3d_params': {'type': 'camshaft', 'length': 450, 'diameter': 25, 'lobes': 8}
            },
            'connecting_rod': {
                'description': 'Connects piston to crankshaft.',
                'materials': ['Forged steel', 'Aluminum'],
                'applications': ['Power transmission', 'Motion conversion'],
                'color': '#8B0000',
                '3d_params': {'type': 'connecting_rod', 'length': 150, 'big_end_bore': 50, 'small_end_bore': 22}
            },
            'cylinder_block': {
                'description': 'Main structure of the engine containing cylinders.',
                'materials': ['Cast iron', 'Aluminum'],
                'applications': ['Cylinder housing', 'Structural support'],
                'color': '#2F4F4F',
                '3d_params': {'type': 'cylinder_block', 'length': 500, 'width': 350, 'height': 300, 'cylinders': 4, 'bore': 86}
            },
            'drive_shaft': {
                'description': 'Transmits power from transmission to wheels.',
                'materials': ['Steel', 'Carbon fiber'],
                'applications': ['Power transmission', 'Torque delivery'],
                'color': '#4682B4',
                '3d_params': {'type': 'drive_shaft', 'length': 1300, 'diameter': 70}
            },
            'flywheel': {
                'description': 'Stores rotational energy and smooths engine operation.',
                'materials': ['Cast iron', 'Steel'],
                'applications': ['Energy storage', 'Engine smoothing'],
                'color': '#696969',
                '3d_params': {'type': 'flywheel', 'diameter': 350, 'thickness': 30, 'teeth': 130}
            },
            'knuckle': {
                'description': 'Connects wheel assembly to suspension components.',
                'materials': ['Cast iron', 'Aluminum'],
                'applications': ['Wheel support', 'Steering pivot'],
                'color': '#B22222',
                '3d_params': {'type': 'knuckle', 'height': 250, 'width': 150, 'depth': 120}
            },
            'muffler': {
                'description': 'Reduces exhaust noise and emissions.',
                'materials': ['Steel', 'Fiberglass', 'Perforated tubes'],
                'applications': ['Noise reduction', 'Exhaust treatment'],
                'color': '#A0522D',
                '3d_params': {'type': 'muffler', 'length': 500, 'width': 250, 'height': 150}
            },
            'pulley': {
                'description': 'Transfers power via belt to various engine accessories.',
                'materials': ['Steel', 'Aluminum', 'Cast iron'],
                'applications': ['Power transmission', 'Accessory drive'],
                'color': '#D2691E',
                '3d_params': {'type': 'pulley', 'diameter': 120, 'width': 30, 'grooves': 6}
            },
            'sensor': {
                'description': 'Monitors various engine and vehicle parameters.',
                'materials': ['Electronic components', 'Plastic housing'],
                'applications': ['Data collection', 'System monitoring'],
                'color': '#00CED1',
                '3d_params': {'type': 'sensor', 'body_length': 40, 'body_diameter': 18, 'connector_size': [20, 20, 15]}
            },
            'shock_absorber': {
                'description': 'Dampens suspension movement for ride comfort.',
                'materials': ['Steel', 'Hydraulic fluid', 'Seals'],
                'applications': ['Vibration damping', 'Ride control'],
                'color': '#FF4500',
                '3d_params': {'type': 'shock_absorber', 'extended_length': 550, 'compressed_length': 350, 'diameter': 50}
            },
            'spring': {
                'description': 'Supports vehicle weight and absorbs road impacts.',
                'materials': ['Spring steel', 'Composite materials'],
                'applications': ['Load support', 'Impact absorption'],
                'color': '#32CD32',
                '3d_params': {'type': 'spring', 'free_length': 300, 'diameter': 150, 'coils': 7, 'wire_diameter': 15}
            },
            'steering_rack': {
                'description': 'Converts steering wheel rotation to wheel movement.',
                'materials': ['Steel', 'Aluminum'],
                'applications': ['Steering control', 'Direction change'],
                'color': '#8A2BE2',
                '3d_params': {'type': 'steering_rack', 'length': 1200, 'diameter': 60}
            },
            'strut': {
                'description': 'Combined spring and shock absorber unit.',
                'materials': ['Steel', 'Spring coils', 'Hydraulic components'],
                'applications': ['Suspension support', 'Ride control'],
                'color': '#006400',
                '3d_params': {'type': 'strut', 'length': 600, 'spring_diameter': 160, 'shock_diameter': 55}
            },
            'tappet': {
                'description': 'Transfers motion from camshaft to valves.',
                'materials': ['Hardened steel', 'Cast iron'],
                'applications': ['Valve actuation', 'Clearance adjustment'],
                'color': '#8B008B',
                '3d_params': {'type': 'tappet', 'diameter': 20, 'height': 25}
            },
            'throttle_body': {
                'description': 'Controls airflow into the engine.',
                'materials': ['Aluminum', 'Plastic', 'Electronic components'],
                'applications': ['Air control', 'Engine power regulation'],
                'color': '#FF69B4',
                '3d_params': {'type': 'throttle_body', 'bore_diameter': 70, 'width': 120, 'height': 100}
            },
            'torque_converter': {
                'description': 'Transfers power from engine to automatic transmission.',
                'materials': ['Steel', 'Aluminum', 'Hydraulic fluid'],
                'applications': ['Power coupling', 'Torque multiplication'],
                'color': '#20B2AA',
                '3d_params': {'type': 'torque_converter', 'diameter': 300, 'height': 150}
            },
            'vvt_actuator': {
                'description': 'Variable valve timing control mechanism.',
                'materials': ['Steel', 'Electronic components'],
                'applications': ['Valve timing adjustment', 'Performance optimization'],
                'color': '#9370DB',
                '3d_params': {'type': 'vvt_actuator', 'diameter': 80, 'height': 50}
            },
            'wheel_bearing': {
                'description': 'Allows wheel to rotate smoothly on axle.',
                'materials': ['Steel balls', 'Bearing races', 'Grease'],
                'applications': ['Wheel rotation', 'Load bearing'],
                'color': '#87CEEB',
                '3d_params': {'type': 'wheel_bearing', 'outer_diameter': 80, 'inner_diameter': 40, 'width': 40}
            },
            'engine_cover': {
                'description': 'Protective and aesthetic cover for engine components.',
                'materials': ['Plastic', 'Carbon fiber', 'Aluminum'],
                'applications': ['Engine protection', 'Aesthetic enhancement'],
                'color': '#DDA0DD',
                '3d_params': {'type': 'engine_cover', 'length': 600, 'width': 400, 'height': 100}
            },
            'timing_chain': {
                'description': 'Metal chain that synchronizes crankshaft and camshaft.',
                'materials': ['Steel', 'Metal links'],
                'applications': ['Valve timing', 'Engine synchronization'],
                'color': '#B0C4DE',
                '3d_params': {'type': 'timing_chain', 'links': 120, 'width': 15}
            },
            'intake_manifold': {
                'description': 'Distributes air/fuel mixture to engine cylinders.',
                'materials': ['Aluminum', 'Plastic', 'Cast iron'],
                'applications': ['Air distribution', 'Fuel mixing'],
                'color': '#F0E68C',
                '3d_params': {'type': 'intake_manifold', 'length': 450, 'width': 250, 'height': 150, 'runners': 4}
            },
            'oil_pan': {
                'description': 'Reservoir that holds engine oil.',
                'materials': ['Steel', 'Aluminum', 'Cast aluminum'],
                'applications': ['Oil storage', 'Oil collection'],
                'color': '#DAA520',
                '3d_params': {'type': 'oil_pan', 'length': 400, 'width': 250, 'depth': 120}
            },
            'pcv_valve': {
                'description': 'Positive crankcase ventilation valve for emission control.',
                'materials': ['Plastic', 'Metal', 'Rubber diaphragm'],
                'applications': ['Emission control', 'Crankcase ventilation'],
                'color': '#CD853F',
                '3d_params': {'type': 'pcv_valve', 'length': 50, 'diameter': 20}
            },
            'ignition_coil': {
                'description': 'Transforms battery voltage to high voltage for spark plugs.',
                'materials': ['Copper windings', 'Iron core', 'Plastic housing'],
                'applications': ['Voltage transformation', 'Ignition system'],
                'color': '#FF6B6B',
                '3d_params': {'type': 'ignition_coil', 'length': 100, 'width': 40, 'height': 50}
            },
            'crankshaft': {
                'description': 'Converts piston linear motion to rotational motion.',
                'materials': ['Forged steel', 'Cast iron'],
                'applications': ['Motion conversion', 'Power output'],
                'color': '#4169E1',
                '3d_params': {'type': 'crankshaft', 'length': 600, 'throws': 4, 'main_journal_diameter': 60}
            },
            'engine': {
                'description': 'Complete internal combustion engine assembly.',
                'materials': ['Various metals', 'Composite materials'],
                'applications': ['Power generation', 'Vehicle propulsion'],
                'color': '#FF0000',
                '3d_params': {'type': 'engine', 'length': 800, 'width': 700, 'height': 750}
            }
        }
    
    def create_training_dataset_yaml(self):
        """Create YAML configuration for training with corrected classes"""
        yaml_content = {
            'path': '/Users/rajenderrao/rntbci/datasets',
            'train': 'train/images',
            'val': 'val/images',
            'test': 'test/images',
            'nc': len(self.class_names),
            'names': {i: name for i, name in enumerate(self.class_names)}
        }
        
        yaml_path = '/Users/rajenderrao/rntbci/datasets/dataset.yaml'
        os.makedirs(os.path.dirname(yaml_path), exist_ok=True)
        
        with open(yaml_path, 'w') as f:
            yaml.dump(yaml_content, f, default_flow_style=False)
        
        logger.info(f"Created dataset YAML at {yaml_path}")
        return yaml_path
    
    def fix_label_files(self, dataset_path):
        """Fix label files by replacing incorrect class IDs"""
        logger.info("Fixing label files with correct class mappings...")
        
        # Define the corrections needed
        corrections = {
            # Map the problematic classes to proper ones based on context
            # You'll need to provide the specific mapping logic
            '1': '1',   # 431 -> alternator
            '2': '2',   # 431 -> battery  
            '4': '4',   # 431 -> brake_disc
            '5': '5',   # 431 -> brake_pad
            '7': '7',   # 431 -> carburetor
            '9': '9',   # 33 -> engine_block
            '10': '10', # 461 -> exhaust_manifold
            '13': '13', # 431 -> fan_belt
            '19': '19', # 431 -> intake_manifold
            '20': '20', # 431 -> muffler
            '21': '21', # 461 -> oil_filter
            '22': '22', # 431 -> piston_ring
            '23': '23', # 431 -> pulley
            '24': '24', # 461 -> shock_absorber
            '25': '25', # 431 -> spring
        }
        
        # Process all label files in train/val/test directories
        for split in ['train', 'val', 'test']:
            labels_dir = os.path.join(dataset_path, split, 'labels')
            if os.path.exists(labels_dir):
                for label_file in os.listdir(labels_dir):
                    if label_file.endswith('.txt'):
                        self.fix_single_label_file(
                            os.path.join(labels_dir, label_file), 
                            corrections
                        )
    
    def fix_single_label_file(self, file_path, corrections):
        """Fix a single label file"""
        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()
            
            fixed_lines = []
            for line in lines:
                parts = line.strip().split()
                if parts:
                    class_id = parts[0]
                    if class_id in corrections:
                        parts[0] = corrections[class_id]
                    fixed_lines.append(' '.join(parts) + '\n')
            
            with open(file_path, 'w') as f:
                f.writelines(fixed_lines)
                
        except Exception as e:
            logger.error(f"Error fixing label file {file_path}: {e}")
    
    def train_corrected_model(self):
        """Train a new model with corrected class mappings"""
        try:
            logger.info("Starting model training with corrected classes...")
            
            # Create dataset YAML
            yaml_path = self.create_training_dataset_yaml()
            
            # Fix existing label files if dataset exists
            dataset_path = '/Users/rajenderrao/rntbci/datasets'
            if os.path.exists(dataset_path):
                self.fix_label_files(dataset_path)
            
            # Initialize model for training
            model = YOLO('yolov8x.pt')  # Start with pretrained model
            
            # Training parameters
            training_params = {
                'data': yaml_path,
                'epochs': 100,
                'imgsz': 640,
                'batch': 16,
                'workers': 4,
                'device': 'cpu',  # Use 'cuda' if GPU available
                'project': '/Users/rajenderrao/rntbci/runs',
                'name': 'corrected_automotive_detector',
                'exist_ok': True,
                'patience': 20,
                'save_period': 10
            }
            
            # Start training
            results = model.train(**training_params)
            
            logger.info("✅ Model training completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Training failed: {e}")
            return False
    
    def detect_components(self, image_data):
        """Detect automotive components with 3D parameters if available"""
        if not self.model_loaded:
            return {
                'success': False,
                'error': 'YOLO model not loaded',
                'detections': []
            }
        
        try:
            # Convert base64 to image
            image = self.base64_to_image(image_data)
            
            if image is None:
                return {
                    'success': False,
                    'error': 'Invalid image data',
                    'detections': []
                }
            
            # Run detection with lower confidence threshold for better detection
            results = self.yolo_model(image, conf=0.2, iou=0.6, verbose=False)
            
            detections = []
            if results[0].boxes is not None:
                boxes = results[0].boxes
                
                for i, box in enumerate(boxes):
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Use corrected class names
                    if cls_id < len(self.class_names):
                        class_name = self.class_names[cls_id]
                        
                        detection = {
                            'class': class_name,
                            'class_id': cls_id,
                            'confidence': conf,
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)],
                            'area': int((x2 - x1) * (y2 - y1)),
                        }
                        
                        # Extract 3D parameters from model if available
                        if self.is_3d_aware and hasattr(results[0], 'params'):
                            # Extract 3D parameters from model output
                            params_raw = results[0].params[i] if i < len(results[0].params) else None
                            if params_raw is not None:
                                detection['3d_params_from_model'] = self.parse_3d_params(params_raw, class_name)
                                detection['3d_source'] = 'model'
                            else:
                                # Fallback to knowledge base
                                detection['knowledge'] = self.component_knowledge.get(class_name, {})
                                detection['3d_source'] = 'knowledge_base'
                        else:
                            # Use knowledge base as fallback
                            detection['knowledge'] = self.component_knowledge.get(class_name, {
                                'description': f'Automotive component: {class_name}',
                                'materials': ['Various materials'],
                                'applications': ['Automotive applications'],
                                'color': '#666666'
                            })
                            detection['3d_source'] = 'knowledge_base'
                        
                        detections.append(detection)
            
            return {
                'success': True,
                'detections': detections,
                'model_info': {
                    'classes': len(self.class_names),
                    'is_3d_aware': self.is_3d_aware,
                    'total_detections': len(detections)
                }
            }
            
        except Exception as e:
            logger.error(f"Detection error: {e}")
            return {
                'success': False,
                'error': str(e),
                'detections': []
            }
    
    def is_3d_aware_model(self):
        """Check if the loaded model is 3D-aware (outputs 3D parameters)"""
        if not hasattr(self, 'yolo_model') or not self.model_loaded:
            return False
        
        try:
            # Check if the model has custom 3D detection head
            if hasattr(self.yolo_model.model, 'model'):
                for module in self.yolo_model.model.model.modules():
                    if hasattr(module, 'cv3d'):  # Our custom 3D head
                        return True
            return False
        except:
            return False
    
    def extract_3d_params_from_model(self, results, detection_index):
        """Extract 3D parameters from model output if available"""
        try:
            # Check if results contain 3D parameter data
            if hasattr(results[0], 'params') and results[0].params is not None:
                if detection_index < len(results[0].params):
                    params_tensor = results[0].params[detection_index]
                    # Convert tensor to list of floats
                    params_list = params_tensor.cpu().numpy().tolist()
                    return self.format_3d_params(params_list)
            
            # Alternative: check if the model output has extended dimensions
            if hasattr(results[0], 'boxes') and results[0].boxes is not None:
                # Check if there are extra dimensions beyond standard YOLO output
                box_data = results[0].boxes.data
                if box_data.shape[1] > 6:  # Standard YOLO has 6 columns: x1,y1,x2,y2,conf,cls
                    extra_params = box_data[detection_index, 6:].cpu().numpy().tolist()
                    if len(extra_params) >= 10:  # Our 3D parameter count
                        return self.format_3d_params(extra_params[:10])
            
            return None
        except Exception as e:
            logger.warning(f"Could not extract 3D parameters from model: {e}")
            return None
    
    def format_3d_params(self, raw_params):
        """Format raw 3D parameters into a structured dictionary"""
        if len(raw_params) < 10:
            return None
        
        return {
            'dimension_1': float(raw_params[0]),
            'dimension_2': float(raw_params[1]),
            'dimension_3': float(raw_params[2]),
            'dimension_4': float(raw_params[3]),
            'dimension_5': float(raw_params[4]),
            'radius': float(raw_params[5]),
            'height': float(raw_params[6]),
            'width': float(raw_params[7]),
            'depth': float(raw_params[8]),
            'special_param': float(raw_params[9])
        }
    
    def parse_3d_params(self, params_raw, class_name):
        """Parse 3D parameters based on component type"""
        if params_raw is None:
            return None
        
        # Convert tensor to list if needed
        if hasattr(params_raw, 'cpu'):
            params = params_raw.cpu().numpy().tolist()
        else:
            params = list(params_raw)
        
        # Component-specific parameter mapping
        param_mappings = {
            'alternator': {
                'body_radius': params[0] if len(params) > 0 else 70,
                'body_height': params[1] if len(params) > 1 else 120,
                'pulley_radius': params[2] if len(params) > 2 else 40,
                'pulley_height': params[3] if len(params) > 3 else 30,
                'type': 'alternator'
            },
            'brake_rotor': {
                'outer_radius': params[0] if len(params) > 0 else 150,
                'inner_radius': params[1] if len(params) > 1 else 30,
                'height': params[2] if len(params) > 2 else 25,
                'bolt_holes': int(params[3]) if len(params) > 3 else 5,
                'bolt_circle': params[4] if len(params) > 4 else 70,
                'type': 'brake_rotor'
            },
            'spark_plug': {
                'length': params[0] if len(params) > 0 else 80,
                'thread_diameter': params[1] if len(params) > 1 else 14,
                'hex_size': params[2] if len(params) > 2 else 16,
                'type': 'spark_plug'
            },
            'piston': {
                'diameter': params[0] if len(params) > 0 else 86,
                'height': params[1] if len(params) > 1 else 75,
                'pin_diameter': params[2] if len(params) > 2 else 22,
                'type': 'piston'
            },
            'radiator': {
                'width': params[0] if len(params) > 0 else 600,
                'height': params[1] if len(params) > 1 else 400,
                'thickness': params[2] if len(params) > 2 else 50,
                'type': 'radiator'
            },
            'oil_filter': {
                'diameter': params[0] if len(params) > 0 else 80,
                'height': params[1] if len(params) > 1 else 120,
                'type': 'oil_filter'
            },
            'fuel_injector': {
                'length': params[0] if len(params) > 0 else 70,
                'diameter': params[1] if len(params) > 1 else 15,
                'nozzle_length': params[2] if len(params) > 2 else 10,
                'type': 'fuel_injector'
            },
            'steering_rack': {
                'length': params[0] if len(params) > 0 else 1200,
                'diameter': params[1] if len(params) > 1 else 60,
                'type': 'steering_rack'
            }
        }
        
        return param_mappings.get(class_name, {
            'generic_param_1': params[0] if len(params) > 0 else 50,
            'generic_param_2': params[1] if len(params) > 1 else 50,
            'generic_param_3': params[2] if len(params) > 2 else 50,
            'type': 'generic'
        })
    
    def load_3d_parameters_from_file(self):
        """Load 3D parameters from the trained model's parameter file"""
        params_files = [
            '/Users/rajenderrao/rntbci/3d_params_final.json',
            '/Users/rajenderrao/rntbci/3d_params_mapping.json'
        ]
        
        for params_file in params_files:
            if os.path.exists(params_file):
                try:
                    with open(params_file, 'r') as f:
                        self.learned_3d_params = json.load(f)
                    logger.info(f"✅ Loaded 3D parameters from trained model: {params_file}")
                    return True
                except Exception as e:
                    logger.warning(f"Failed to load 3D parameters from {params_file}: {e}")
        
        logger.info("No trained 3D parameters found, using knowledge base")
        self.learned_3d_params = {}
        return False
    
    def get_3d_params_for_class(self, class_name):
        """Get 3D parameters for a class, prioritizing learned parameters"""
        
        # First check if we have learned parameters from the trained model
        if hasattr(self, 'learned_3d_params') and class_name in self.learned_3d_params:
            params = self.learned_3d_params[class_name].copy()
            params['source'] = 'trained_model'
            params['type'] = class_name
            return params
        
        # Fallback to knowledge base
        knowledge = self.component_knowledge.get(class_name, {})
        if '3d_params' in knowledge:
            params = knowledge['3d_params'].copy()
            params['source'] = 'knowledge_base'
            return params
        
        return None

    def analyze_combined_input(self, image_data=None, text_data=None):
        """Analyze both image and text input for enhanced detection"""
        results = {
            'success': True,
            'detections': [],
            'analysis_type': 'combined',
            'sources': []
        }
        
        # Process image if provided
        if image_data:
            try:
                image_results = self.detect_components(image_data)
                if image_results['success']:
                    for detection in image_results['detections']:
                        detection['source'] = 'image'
                    results['detections'].extend(image_results['detections'])
                    results['sources'].append('image')
                else:
                    logger.warning(f"Image detection failed: {image_results.get('error', 'Unknown error')}")
            except Exception as e:
                logger.error(f"Image analysis error: {e}")
        
        # Process text if provided
        if text_data and text_data.strip():
            try:
                nlp_detections = self.process_nlp_input(text_data)
                for detection in nlp_detections:
                    detection['source'] = 'nlp'
                results['detections'].extend(nlp_detections)
                results['sources'].append('nlp')
            except Exception as e:
                logger.error(f"NLP analysis error: {e}")
        
        # Merge and rank detections
        if results['detections']:
            results['detections'] = self.merge_detections(results['detections'])
        
        # Add model info
        results['model_info'] = {
            'model_type': '3d_aware' if self.is_3d_aware_model() else 'standard',
            'has_trained_3d_params': hasattr(self, 'learned_3d_params') and bool(self.learned_3d_params),
            'total_detections': len(results['detections'])
        }
        
        return results
    
    def merge_detections(self, detections):
        """Merge detections from multiple sources and remove duplicates"""
        merged = {}
        
        for detection in detections:
            part_name = detection['class']
            
            if part_name in merged:
                # Combine confidences and sources
                existing = merged[part_name]
                if detection['source'] == 'image':
                    # Image detection takes precedence for confidence
                    existing['confidence'] = max(existing['confidence'], detection['confidence'])
                    existing['bbox'] = detection.get('bbox')
                    existing['center'] = detection.get('center')
                    existing['area'] = detection.get('area')
                else:
                    # Boost confidence if also detected via NLP
                    existing['confidence'] = min(existing['confidence'] * 1.2, 0.99)
                
                existing['sources'] = list(set(existing.get('sources', []) + [detection['source']]))
                
                if 'matched_keywords' in detection:
                    existing['matched_keywords'] = detection['matched_keywords']
            else:
                detection['sources'] = [detection['source']]
                merged[part_name] = detection
        
        # Sort by confidence
        return sorted(merged.values(), key=lambda x: x['confidence'], reverse=True)
    
    def _analyze_context(self, text_lower):
        """Deeper contextual analysis for common automotive issues"""
        context_bonus = {}
        
        # Electrical issues often point to alternator or battery
        if any(word in text_lower for word in ['electrical', 'lights', 'charging', 'dead', 'start']):
            context_bonus['alternator'] = context_bonus.get('alternator', 0) + 1.5
            context_bonus['battery'] = context_bonus.get('battery', 0) + 1.5
            context_bonus['starter_motor'] = context_bonus.get('starter_motor', 0) + 1.0

        # Braking problems
        if any(word in text_lower for word in ['braking', 'stopping', 'squeal', 'grinding']):
            context_bonus['brake_rotor'] = context_bonus.get('brake_rotor', 0) + 2.0
        
        # Overheating issues
        if any(word in text_lower for word in ['overheating', 'coolant', 'temperature', 'steam']):
            context_bonus['radiator'] = context_bonus.get('radiator', 0) + 2.0
            context_bonus['water_pump'] = context_bonus.get('water_pump', 0) + 1.5
            context_bonus['thermostat'] = context_bonus.get('thermostat', 0) + 1.0
        
        # Engine problems
        if any(word in text_lower for word in ['misfire', 'rough idle', 'engine knock']):
            context_bonus['spark_plug'] = context_bonus.get('spark_plug', 0) + 2.0
            context_bonus['ignition_coil'] = context_bonus.get('ignition_coil', 0) + 1.5
            
        return context_bonus

    def _fuzzy_match(self, pattern, text, threshold=0.7):
        """Simple fuzzy matching logic to find pattern words in text"""
        pattern_words = set(re.findall(r'\w+', pattern.lower()))
        text_words = set(re.findall(r'\w+', text.lower()))
        
        if not pattern_words:
            return False
            
        # Give bonus for exact substring matches
        if pattern in text:
            return True

        # Calculate word overlap ratio
        common_words = pattern_words.intersection(text_words)
        match_ratio = len(common_words) / len(pattern_words)
        return match_ratio >= threshold

    def generate_3d_model_freecad(self, component_name, params):
        """Generate a 3D model using FreeCAD via script execution"""
        if not self.freecad_available:
            logger.warning("FreeCAD not available, cannot generate 3D model")
            return None
        
        try:
            # Create output directory
            output_dir = "/tmp/automotive_3d_models"
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate FreeCAD Python script
            script_content = self.generate_freecad_script(component_name, params, output_dir)
            
            # Write script to temporary file
            script_path = f"/tmp/freecad_script_{int(time.time())}.py"
            with open(script_path, 'w') as f:
                f.write(script_content)
            
            # Execute FreeCAD script
            freecad_cmd = ['/Applications/FreeCAD.app/Contents/MacOS/FreeCAD', '--console', script_path]
            
            process = subprocess.run(
                freecad_cmd,
                capture_output=True,
                text=True,
                timeout=60  # 60 seconds timeout
            )
            
            # Find generated STL file
            stl_files = [f for f in os.listdir(output_dir) if f.endswith('.stl') and component_name in f]
            
            if stl_files:
                stl_path = os.path.join(output_dir, stl_files[-1])  # Get the latest file
                logger.info(f"✅ 3D model generated: {stl_path}")
                
                return {
                    'success': True,
                    'model_path': stl_path,
                    'component': component_name,
                    'parameters': params,
                    'format': 'STL',
                    'filename': stl_files[-1]
                }
            else:
                logger.error("No STL file was generated")
                return None
            
        except subprocess.TimeoutExpired:
            logger.error("FreeCAD script execution timed out")
            return None
        except Exception as e:
            logger.error(f"FreeCAD 3D model generation failed: {e}")
            return None
        finally:
            # Clean up script file
            try:
                if 'script_path' in locals():
                    os.remove(script_path)
            except:
                pass
    
    def generate_freecad_script(self, component_name, params, output_dir):
        """Generate FreeCAD Python script for creating 3D models"""
        timestamp = int(time.time())
        filename = f"{component_name}_{timestamp}.stl"
        output_path = os.path.join(output_dir, filename)
        
        if component_name == 'brake_rotor':
            return self.create_brake_rotor_script(params, output_path)
        elif component_name == 'alternator':
            return self.create_alternator_script(params, output_path)
        elif component_name == 'spark_plug':
            return self.create_spark_plug_script(params, output_path)
        elif component_name == 'oil_filter':
            return self.create_oil_filter_script(params, output_path)
        elif component_name == 'radiator':
            return self.create_radiator_script(params, output_path)
        elif component_name == 'piston':
            return self.create_piston_script(params, output_path)
        else:
            return self.create_generic_component_script(component_name, params, output_path)
    
    def create_brake_rotor_script(self, params, output_path):
        """Generate FreeCAD script for brake rotor"""
        outer_radius = params.get('outer_radius', 150)
        inner_radius = params.get('inner_radius', 30)
        height = params.get('height', 25)
        bolt_holes = params.get('bolt_holes', 5)
        bolt_circle = params.get('bolt_circle', 70)
        
        return f"""
import FreeCAD
import Part
import math

# Create document
doc = FreeCAD.newDocument("BrakeRotor")

# Create main disc
outer_cylinder = Part.makeCylinder({outer_radius}, {height})
inner_cylinder = Part.makeCylinder({inner_radius}, {height})
rotor = outer_cylinder.cut(inner_cylinder)

# Add bolt holes
bolt_hole_radius = 8
for i in range({bolt_holes}):
    angle = (2 * math.pi * i) / {bolt_holes}
    x = {bolt_circle} * math.cos(angle)
    y = {bolt_circle} * math.sin(angle)
    hole = Part.makeCylinder(bolt_hole_radius, {height})
    hole.translate(FreeCAD.Vector(x, y, 0))
    rotor = rotor.cut(hole)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "BrakeRotor")
obj.Shape = rotor
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Brake rotor exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_alternator_script(self, params, output_path):
        """Generate FreeCAD script for alternator"""
        body_radius = params.get('body_radius', 70)
        body_height = params.get('body_height', 120)
        pulley_radius = params.get('pulley_radius', 40)
        pulley_height = params.get('pulley_height', 30)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("Alternator")

# Create main body
body = Part.makeCylinder({body_radius}, {body_height})

# Create pulley
pulley = Part.makeCylinder({pulley_radius}, {pulley_height})
pulley.translate(FreeCAD.Vector(0, 0, {body_height}))

# Combine body and pulley
alternator = body.fuse(pulley)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "Alternator")
obj.Shape = alternator
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Alternator exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_spark_plug_script(self, params, output_path):
        """Generate FreeCAD script for spark plug"""
        length = params.get('length', 80)
        thread_diameter = params.get('thread_diameter', 14)
        hex_size = params.get('hex_size', 16)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("SparkPlug")

# Create threaded portion
threaded_part = Part.makeCylinder({thread_diameter}/2, {length}/2)

# Create hex portion (simplified as cylinder)
hex_height = {length}/4
hex_radius = {hex_size}/2
hex_part = Part.makeCylinder(hex_radius, hex_height)
hex_part.translate(FreeCAD.Vector(0, 0, {length}/2))

# Create electrode (tip)
electrode = Part.makeCylinder(2, {length}/4)
electrode.translate(FreeCAD.Vector(0, 0, -{length}/4))

# Combine parts
spark_plug = threaded_part.fuse(hex_part).fuse(electrode)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "SparkPlug")
obj.Shape = spark_plug
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Spark plug exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_oil_filter_script(self, params, output_path):
        """Generate FreeCAD script for oil filter"""
        diameter = params.get('diameter', 80)
        height = params.get('height', 120)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("OilFilter")

# Create main cylindrical body
main_body = Part.makeCylinder({diameter}/2, {height})

# Create top and bottom caps
cap_thickness = 5
top_cap = Part.makeCylinder({diameter}/2 - 2, cap_thickness)
bottom_cap = Part.makeCylinder({diameter}/2 - 2, cap_thickness)

top_cap.translate(FreeCAD.Vector(0, 0, {height}))
bottom_cap.translate(FreeCAD.Vector(0, 0, -cap_thickness))

# Combine
oil_filter = main_body.fuse(top_cap).fuse(bottom_cap)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "OilFilter")
obj.Shape = oil_filter
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Oil filter exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_radiator_script(self, params, output_path):
        """Generate FreeCAD script for radiator"""
        width = params.get('width', 600)
        height = params.get('height', 400)
        thickness = params.get('thickness', 50)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("Radiator")

# Create main radiator body
radiator_body = Part.makeBox({width}, {thickness}, {height})

# Create inlet and outlet pipes
pipe_radius = 20
inlet_pipe = Part.makeCylinder(pipe_radius, {thickness} + 40)
outlet_pipe = Part.makeCylinder(pipe_radius, {thickness} + 40)

# Position pipes
inlet_pipe.translate(FreeCAD.Vector({width} * 0.2, -20, {height} * 0.8))
outlet_pipe.translate(FreeCAD.Vector({width} * 0.8, -20, {height} * 0.2))

# Combine
radiator = radiator_body.fuse(inlet_pipe).fuse(outlet_pipe)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "Radiator")
obj.Shape = radiator
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Radiator exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_piston_script(self, params, output_path):
        """Generate FreeCAD script for piston"""
        diameter = params.get('diameter', 86)
        height = params.get('height', 75)
        pin_diameter = params.get('pin_diameter', 22)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("Piston")

# Create main piston body
piston_body = Part.makeCylinder({diameter}/2, {height})

# Create piston pin hole
pin_hole = Part.makeCylinder({pin_diameter}/2, {diameter})
pin_hole.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), 90)
pin_hole.translate(FreeCAD.Vector(0, 0, {height}/2))

# Cut pin hole
piston = piston_body.cut(pin_hole)

# Create compression rings (grooves)
for i in range(3):
    ring_groove = Part.makeCylinder({diameter}/2 + 1, 2)
    ring_groove.translate(FreeCAD.Vector(0, 0, {height} - 10 - (i * 8)))
    piston = piston.cut(ring_groove)

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "Piston")
obj.Shape = piston
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Piston exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""
    
    def create_generic_component_script(self, component_name, params, output_path):
        """Generate FreeCAD script for generic component"""
        length = params.get('length', 100)
        width = params.get('width', 50)
        height = params.get('height', 50)
        
        return f"""
import FreeCAD
import Part

# Create document
doc = FreeCAD.newDocument("GenericComponent")

# Create basic box shape
component = Part.makeBox({length}, {width}, {height})

# Create FreeCAD object and export
obj = doc.addObject("Part::Feature", "{component_name.replace(' ', '_')}")
obj.Shape = component
doc.recompute()

# Export to STL
obj.Shape.exportStl(r"{output_path}")
print("Generic component exported to: {output_path}")

# Close FreeCAD
FreeCAD.closeDocument(doc.Name)
"""

    def process_nlp_input(self, text_data):
        """Process natural language input to identify automotive components"""
        detections = []
        text_lower = text_data.lower()
        
        # Check smart patterns first
        for part_name, patterns in self.smart_patterns.items():
            confidence = 0
            matched_keywords = []
            
            # Check symptoms
            for symptom in patterns.get('symptoms', []):
                if self._fuzzy_match(symptom, text_lower):
                    confidence += 0.3
                    matched_keywords.append(f"symptom: {symptom}")
            
            # Check descriptions
            for desc in patterns.get('descriptions', []):
                if self._fuzzy_match(desc, text_lower):
                    confidence += 0.25
                    matched_keywords.append(f"description: {desc}")
            
            # Check locations
            for location in patterns.get('locations', []):
                if self._fuzzy_match(location, text_lower):
                    confidence += 0.2
                    matched_keywords.append(f"location: {location}")
            
            # Check direct keywords
            for keyword in patterns.get('keywords', []):
                if keyword in text_lower:
                    confidence += 0.4
                    matched_keywords.append(f"keyword: {keyword}")
            
            # Check sounds
            for sound in patterns.get('sounds', []):
                if self._fuzzy_match(sound, text_lower):
                    confidence += 0.15
                    matched_keywords.append(f"sound: {sound}")
            
            if confidence > 0.3:  # Threshold for detection
                detections.append({
                    'class': part_name,
                    'confidence': min(confidence, 0.95),
                    'matched_keywords': matched_keywords,
                    'detection_source': 'smart_patterns'
                })
        
        # Check basic keywords as fallback
        for part_name, keywords in self.basic_keywords.items():
            if part_name not in [d['class'] for d in detections]:  # Avoid duplicates
                for keyword in keywords:
                    if keyword in text_lower:
                        detections.append({
                            'class': part_name,
                            'confidence': 0.6,
                            'matched_keywords': [f"basic_keyword: {keyword}"],
                            'detection_source': 'basic_keywords'
                        })
                        break
        
        # Apply contextual analysis
        context_bonus = self._analyze_context(text_lower)
        for detection in detections:
            part_name = detection['class']
            if part_name in context_bonus:
                detection['confidence'] = min(detection['confidence'] * context_bonus[part_name], 0.99)
                detection['context_boost'] = context_bonus[part_name]
        
        # Sort by confidence
        detections.sort(key=lambda x: x['confidence'], reverse=True)
        
        return detections

    def base64_to_image(self, image_data):
        """Convert base64 image data to PIL Image"""
        try:
            # Remove data URL prefix if present
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            # Decode base64
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            return image
        except Exception as e:
            logger.error(f"Error converting base64 to image: {e}")
            return None

# Initialize the backend
ai_backend = AutomotiveAIBackend()

# --- API Routes ---

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/detect', methods=['POST'])
def detect():
    """API endpoint for component detection from image"""
    data = request.get_json()
    if not data or 'image' not in data:
        return jsonify({'success': False, 'error': 'No image data provided'}), 400
    
    results = ai_backend.detect_components(data['image'])
    return jsonify(results)

@app.route('/analyze_text', methods=['POST'])
def analyze_text():
    """API endpoint for text-based part analysis"""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'success': False, 'error': 'No text provided'}), 400
        
    results = ai_backend.analyze_text_for_parts(data['text'])
    return jsonify(results)

@app.route('/analyze_combined', methods=['POST'])
def analyze_combined():
    """API endpoint for combined image and text analysis"""
    data = request.get_json()
    image_data = data.get('image')
    text_data = data.get('text')
    
    if not image_data and not text_data:
        return jsonify({'success': False, 'error': 'No image or text data provided'}), 400
        
    results = ai_backend.analyze_combined_input(image_data, text_data)
    return jsonify(results)

@app.route('/class_mapping', methods=['GET'])
def get_class_mapping():
    """Return the corrected class mapping"""
    mapping_info = ai_backend.get_class_mapping_info()
    return jsonify(mapping_info)

@app.route('/train_model', methods=['POST'])
def train_model():
    """API endpoint to trigger model training with corrected classes"""
    # This is a long-running task, should be handled by a task queue in production
    success = ai_backend.train_corrected_model()
    if success:
        return jsonify({'success': True, 'message': 'Model training started successfully.'})
    else:
        return jsonify({'success': False, 'message': 'Model training failed to start.'}), 500

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """Main API endpoint for frontend - handles both image and text analysis"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        image_data = data.get('image')
        text_data = data.get('text')
        
        if not image_data and not text_data:
            return jsonify({'success': False, 'error': 'No image or text data provided'}), 400
        
        # Use the combined analysis
        results = ai_backend.analyze_combined_input(image_data, text_data)
        
        # Enhance results with 3D parameters from learned model
        if results['success'] and results['detections']:
            for detection in results['detections']:
                part_name = detection['class']
                # Get learned 3D parameters
                learned_params = ai_backend.get_3d_params_for_class(part_name)
                if learned_params:
                    detection['3d_params_learned'] = learned_params
                    detection['has_learned_params'] = True
                    detection['parameter_source'] = learned_params.get('source', 'unknown')
                else:
                    detection['has_learned_params'] = False
                    detection['parameter_source'] = 'none'
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"API analyze error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/realistic_3d_models.js')
def serve_3d_models_js():
    """Serve the 3D models JavaScript file"""
    return send_from_directory('.', 'realistic_3d_models.js')

@app.route('/generate_3d_model', methods=['POST'])
def generate_3d_model():
    """API endpoint to generate 3D models using FreeCAD"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        component_name = data.get('component')
        params = data.get('params', {})
        
        if not component_name:
            return jsonify({'success': False, 'error': 'No component name provided'}), 400
        
        # Generate 3D model
        result = ai_backend.generate_3d_model_freecad(component_name, params)
        
        if result:
            return jsonify({
                'success': True,
                'model_info': result,
                'message': f'3D model generated for {component_name}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to generate 3D model'
            }), 500
            
    except Exception as e:
        logger.error(f"3D model generation error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/download_3d_model/<filename>')
def download_3d_model(filename):
    """Download generated 3D model files"""
    try:
        model_dir = "/tmp/automotive_3d_models"
        return send_file(
            os.path.join(model_dir, filename),
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    print("🚀 Starting Automotive AI Assistant Backend...")
    print(f"📊 Model loaded: {ai_backend.model_loaded}")
    print(f"🔧 3D parameters loaded: {hasattr(ai_backend, 'learned_3d_params')}")
    print(f"⚙️  FreeCAD available: {ai_backend.freecad_available}")
    print("🌐 Server will be available at http://localhost:5000")
    
    # Use 0.0.0.0 to make it accessible on the network
    app.run(host='0.0.0.0', port=5001, debug=True)
