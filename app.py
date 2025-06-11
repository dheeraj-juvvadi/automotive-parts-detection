#!/usr/bin/env python3
"""
Flask Backend for Automotive Components AI Assistant
Connects the beautiful HTML/CSS/JS frontend with the YOLO model
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import base64
import io
import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

class AutomotiveAIBackend:
    def __init__(self):
        self.load_models()
        self.setup_knowledge_base()
    
    def load_models(self):
        """Load the YOLO model"""
        try:
            model_path = 'runs/detect/automotive_components/weights/best.pt'
            if os.path.exists(model_path):
                self.yolo_model = YOLO(model_path)
                self.model_loaded = True
                logger.info("✅ YOLO model loaded successfully")
            else:
                self.model_loaded = False
                logger.error("❌ YOLO model not found")
        except Exception as e:
            self.model_loaded = False
            logger.error(f"Error loading YOLO model: {e}")
    
    def setup_knowledge_base(self):
        """Setup component knowledge base"""
        self.component_knowledge = {
            'mounting_bracket': {
                'description': 'A structural component used to secure and position other parts in automotive assemblies.',
                'materials': ['Steel', 'Aluminum', 'Plastic composites'],
                'applications': ['Engine mounting', 'Suspension systems', 'Body panels'],
                'specifications': 'Typically requires high tensile strength and corrosion resistance.',
                'color': '#3498db'
            },
            'housing_component': {
                'description': 'Protective enclosures that contain and protect internal mechanisms.',
                'materials': ['Aluminum alloy', 'Plastic', 'Cast iron'],
                'applications': ['Engine components', 'Transmission', 'Electrical systems'],
                'specifications': 'Must provide environmental protection and thermal management.',
                'color': '#e74c3c'
            },
            'clip_assembly': {
                'description': 'Fastening mechanisms that provide quick connection and disconnection.',
                'materials': ['Spring steel', 'Plastic', 'Nylon'],
                'applications': ['Panel fastening', 'Wire harness retention', 'Trim attachment'],
                'specifications': 'Requires specific retention force and durability cycles.',
                'color': '#f39c12'
            },
            'support_bracket': {
                'description': 'Structural elements that provide support and reinforcement.',
                'materials': ['Steel', 'Aluminum', 'Carbon fiber'],
                'applications': ['Frame reinforcement', 'Component support', 'Load distribution'],
                'specifications': 'Must meet specific load-bearing requirements and safety factors.',
                'color': '#27ae60'
            }
        }
        
        self.class_names = ['mounting_bracket', 'housing_component', 'clip_assembly', 'support_bracket']
    
    def detect_components(self, image_data):
        """Detect automotive components in image"""
        if not self.model_loaded:
            return {
                'success': False,
                'error': 'YOLO model not loaded',
                'detections': []
            }
        
        try:
            # Convert base64 to image
            image = self.base64_to_image(image_data)
            
            # Run YOLO detection
            results = self.yolo_model(image, conf=0.4, iou=0.6, verbose=False)
            
            detections = []
            if results[0].boxes is not None:
                boxes = results[0].boxes
                
                # Group detections by class (keep best of each)
                detection_groups = {}
                for box in boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    class_name = self.class_names[cls_id]
                    if class_name not in detection_groups or conf > detection_groups[class_name]['confidence']:
                        detection_groups[class_name] = {
                            'class': class_name,
                            'class_id': cls_id,
                            'confidence': float(conf),
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)],
                            'area': int((x2 - x1) * (y2 - y1)),
                            'knowledge': self.component_knowledge.get(class_name, {})
                        }
                
                detections = list(detection_groups.values())
            
            return {
                'success': True,
                'detections': detections,
                'model_info': {
                    'accuracy': '87.1% mAP50',
                    'classes': len(self.class_names),
                    'inference_time': '~44ms'
                }
            }
            
        except Exception as e:
            logger.error(f"Detection error: {e}")
            return {
                'success': False,
                'error': str(e),
                'detections': []
            }
    
    def base64_to_image(self, base64_string):
        """Convert base64 string to image array"""
        # Remove data URL prefix if present
        if base64_string.startswith('data:image'):
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)
        
        # Convert to PIL Image
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # Convert to numpy array
        image_array = np.array(pil_image)
        
        return image_array
    
    def process_chat_message(self, message, current_detections=None):
        """Process chat message and generate response"""
        message_lower = message.lower()
        
        # Question detection
        question_words = ['what', 'how', 'why', 'when', 'where', 'which', 'who']
        is_question = any(word in message_lower for word in question_words)
        
        if is_question:
            return self.handle_question(message_lower)
        elif any(word in message_lower for word in ['help', 'support', 'guide']):
            return self.get_help_response()
        elif any(word in message_lower for word in ['material', 'specification', 'spec']):
            return self.get_material_info()
        elif current_detections:
            return self.get_current_component_info(message_lower, current_detections)
        else:
            return self.get_general_response()
    
    def handle_question(self, message):
        """Handle question-type messages"""
        if 'mounting bracket' in message or 'bracket' in message:
            return self.get_component_info('mounting_bracket')
        elif 'housing' in message:
            return self.get_component_info('housing_component')
        elif 'clip' in message:
            return self.get_component_info('clip_assembly')
        elif 'support' in message:
            return self.get_component_info('support_bracket')
        elif 'accuracy' in message or 'detection' in message:
            return "Our YOLO model achieves **87.1% mAP50 accuracy**. It can detect 4 types of automotive components with high precision and processes images in ~44ms for real-time analysis."
        else:
            return "I'd be happy to help! Could you be more specific about which automotive component you're asking about?"
    
    def get_component_info(self, component):
        """Get detailed information about a specific component"""
        if component in self.component_knowledge:
            kb = self.component_knowledge[component]
            component_name = component.replace('_', ' ').title()
            
            return f"""📋 **{component_name} Information**

**Description**: {kb['description']}

**Common Materials**: {', '.join(kb['materials'])}

**Applications**: {', '.join(kb['applications'])}

**Specifications**: {kb['specifications']}

Would you like to know anything specific about this component?"""
        else:
            return f"I don't have detailed information about {component} in my knowledge base."
    
    def get_help_response(self):
        """Provide help information"""
        return """🆘 **How I can help you:**

🔍 **Image Analysis**: Upload automotive component images for AI detection
📋 **Component Information**: Ask about mounting brackets, housing components, clips, or support brackets  
🔧 **Technical Specs**: Get material and specification details
💡 **Design Guidance**: Receive manufacturing and design recommendations

**Example questions:**
• "What materials are used for mounting brackets?"
• "Tell me about housing components"
• "What are the specifications for clip assemblies?"

Upload an image or ask me anything about automotive components!"""
    
    def get_material_info(self):
        """Provide material information"""
        return """🔩 **Automotive Component Materials:**

**Mounting Brackets**: Steel, Aluminum, Plastic composites
**Housing Components**: Aluminum alloy, Plastic, Cast iron  
**Clip Assemblies**: Spring steel, Plastic, Nylon
**Support Brackets**: Steel, Aluminum, Carbon fiber

**Material Selection Factors:**
• Strength requirements
• Weight considerations
• Corrosion resistance
• Cost effectiveness
• Manufacturing processes

Need specific information about any material or component?"""
    
    def get_current_component_info(self, message, detections):
        """Provide info about currently detected components"""
        detected_components = [det['class'] for det in detections]
        
        # Check if user asks about specific detected component
        for component in detected_components:
            if component.replace('_', ' ') in message or component in message:
                return self.get_component_info(component)
        
        component_names = [c.replace('_', ' ') for c in detected_components]
        return f"Based on your uploaded image, I detected: {', '.join(component_names)}. What would you like to know about these components?"
    
    def get_general_response(self):
        """Generate general response"""
        return "I'm your automotive components AI assistant. Feel free to upload images for analysis or ask questions about components, materials, or specifications!"

# Initialize backend
ai_backend = AutomotiveAIBackend()

# Routes
@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('.', filename)

@app.route('/api/detect', methods=['POST'])
def detect():
    """Detect automotive components in uploaded image"""
    try:
        data = request.json
        if not data or 'image' not in data:
            return jsonify({
                'success': False,
                'error': 'No image data provided'
            }), 400
        
        result = ai_backend.detect_components(data['image'])
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Detection endpoint error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Process chat message"""
    try:
        data = request.json
        if not data or 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'No message provided'
            }), 400
        
        message = data['message']
        current_detections = data.get('current_detections', [])
        
        response = ai_backend.process_chat_message(message, current_detections)
        
        return jsonify({
            'success': True,
            'response': response
        })
    
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/status', methods=['GET'])
def status():
    """Get system status"""
    return jsonify({
        'model_loaded': ai_backend.model_loaded,
        'available_classes': ai_backend.class_names,
        'model_accuracy': '87.1% mAP50',
        'inference_time': '~44ms'
    })

if __name__ == '__main__':
    print("🚗 Starting Automotive Components AI Assistant Backend...")
    print("Frontend will be available at: http://localhost:5001")
    print("API endpoints:")
    print("  - POST /api/detect - Image detection")
    print("  - POST /api/chat - Chat processing")  
    print("  - GET /api/status - System status")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
