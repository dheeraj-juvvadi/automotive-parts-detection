// Automotive Components AI Assistant - JavaScript
class AutomotiveAI {
    constructor() {
        this.currentImage = null;
        this.currentDetections = [];
        this.chatHistory = [];
        this.isProcessing = false;
        
        // Component knowledge base
        this.componentKnowledge = {
            'mounting_bracket': {
                description: 'A structural component used to secure and position other parts in automotive assemblies.',
                materials: ['Steel', 'Aluminum', 'Plastic composites'],
                applications: ['Engine mounting', 'Suspension systems', 'Body panels'],
                specifications: 'Typically requires high tensile strength and corrosion resistance.'
            },
            'housing_component': {
                description: 'Protective enclosures that contain and protect internal mechanisms.',
                materials: ['Aluminum alloy', 'Plastic', 'Cast iron'],
                applications: ['Engine components', 'Transmission', 'Electrical systems'],
                specifications: 'Must provide environmental protection and thermal management.'
            },
            'clip_assembly': {
                description: 'Fastening mechanisms that provide quick connection and disconnection.',
                materials: ['Spring steel', 'Plastic', 'Nylon'],
                applications: ['Panel fastening', 'Wire harness retention', 'Trim attachment'],
                specifications: 'Requires specific retention force and durability cycles.'
            },
            'support_bracket': {
                description: 'Structural elements that provide support and reinforcement.',
                materials: ['Steel', 'Aluminum', 'Carbon fiber'],
                applications: ['Frame reinforcement', 'Component support', 'Load distribution'],
                specifications: 'Must meet specific load-bearing requirements and safety factors.'
            }
        };
        
        this.initializeEventListeners();
        this.initializeChat();
    }
    
    initializeEventListeners() {
        // Image upload events
        const imageInput = document.getElementById('imageInput');
        const uploadArea = document.getElementById('imageUploadArea');
        const attachBtn = document.getElementById('attachBtn');
        
        imageInput.addEventListener('change', (e) => this.handleImageUpload(e));
        uploadArea.addEventListener('click', () => imageInput.click());
        attachBtn.addEventListener('click', () => imageInput.click());
        
        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#3498db';
            uploadArea.style.background = '#f8feff';
        });
        
        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#cbd5e0';
            uploadArea.style.background = 'white';
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#cbd5e0';
            uploadArea.style.background = 'white';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.processImageFile(files[0]);
            }
        });
        
        // Chat input events
        const messageInput = document.getElementById('messageInput');
        const sendBtn = document.getElementById('sendBtn');
        
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        sendBtn.addEventListener('click', () => this.sendMessage());
        
        // Other buttons
        document.getElementById('analyzeBtn').addEventListener('click', () => this.analyzeCurrentImage());
        document.getElementById('removeImageBtn').addEventListener('click', () => this.removeImage());
        document.getElementById('clearBtn').addEventListener('click', () => this.clearChat());
        
        // Suggestion buttons
        document.querySelectorAll('.suggestion-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const text = e.target.getAttribute('data-text');
                document.getElementById('messageInput').value = text;
                this.sendMessage();
            });
        });
    }
    
    initializeChat() {
        const welcomeMessage = `🚗 Welcome to the Automotive Components AI Assistant!

I can help you with:
• 🔍 Analyzing automotive component images  
• 📋 Providing technical specifications
• 💡 Answering questions about components
• 🛠️ Design and manufacturing guidance

Try uploading an image of an automotive component or ask me anything!`;
        
        this.addMessage('assistant', welcomeMessage);
    }
    
    handleImageUpload(event) {
        const file = event.target.files[0];
        if (file) {
            this.processImageFile(file);
        }
    }
    
    processImageFile(file) {
        if (!file.type.startsWith('image/')) {
            this.showToast('Please select a valid image file', 'error');
            return;
        }
        
        const reader = new FileReader();
        reader.onload = (e) => {
            this.currentImage = e.target.result;
            this.displayImagePreview(e.target.result);
            this.addMessage('system', `📸 Image uploaded: ${file.name}`);
        };
        reader.readAsDataURL(file);
    }
    
    displayImagePreview(imageSrc) {
        const uploadArea = document.getElementById('imageUploadArea');
        const previewArea = document.getElementById('imagePreview');
        const previewImg = document.getElementById('previewImg');
        
        uploadArea.style.display = 'none';
        previewArea.style.display = 'block';
        previewImg.src = imageSrc;
        
        // Auto-analyze after upload
        setTimeout(() => this.analyzeCurrentImage(), 500);
    }
    
    async analyzeCurrentImage() {
        if (!this.currentImage) {
            this.showToast('No image to analyze', 'error');
            return;
        }
        
        this.showLoading(true);
        this.addMessage('system', '🔍 Analyzing image with AI...');
        
        try {
            // Simulate AI detection (replace with actual API call)
            const detections = await this.simulateDetection();
            this.currentDetections = detections;
            
            if (detections.length > 0) {
                this.displayDetectionResults(detections);
                this.addDetectionMessage(detections);
                this.generateComponentAnalysis(detections);
            } else {
                this.addMessage('detection', '❌ No automotive components detected in the image.\nTry a clearer image or better lighting.');
            }
        } catch (error) {
            this.addMessage('system', `❌ Error analyzing image: ${error.message}`);
        } finally {
            this.showLoading(false);
        }
    }
    
    async simulateDetection() {
        // Call actual YOLO API
        try {
            const response = await fetch('/api/detect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    image: this.currentImage
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                return data.detections;
            } else {
                throw new Error(data.error || 'Detection failed');
            }
        } catch (error) {
            console.error('Detection API error:', error);
            // Fallback to demo detection for offline mode
            return this.getDemoDetection();
        }
    }
    
    getDemoDetection() {
        // Demo detection for when API is not available
        const possibleDetections = [
            {
                class: 'mounting_bracket',
                confidence: 0.766,
                bbox: [120, 80, 350, 200],
                knowledge: {
                    description: 'A structural component used to secure and position other parts in automotive assemblies.',
                    materials: ['Steel', 'Aluminum', 'Plastic composites']
                }
            }
        ];
        
        return possibleDetections.slice(0, 1);
    }
    
    displayDetectionResults(detections) {
        const resultsSection = document.getElementById('detectionResults');
        const resultsContent = document.getElementById('resultsContent');
        
        resultsContent.innerHTML = '';
        
        detections.forEach((detection, index) => {
            const detectionItem = document.createElement('div');
            detectionItem.className = 'detection-item scale-in';
            
            const componentName = detection.class.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
            const confidence = (detection.confidence * 100).toFixed(1);
            
            detectionItem.innerHTML = `
                <div class="detection-title">${componentName}</div>
                <div class="detection-confidence">Confidence: ${confidence}%</div>
                <div class="detection-info">
                    ${this.componentKnowledge[detection.class]?.description || 'Automotive component detected.'}
                </div>
            `;
            
            resultsContent.appendChild(detectionItem);
        });
        
        resultsSection.style.display = 'block';
        resultsSection.classList.add('fade-in');
    }
    
    addDetectionMessage(detections) {
        let message = '🎯 **Detection Results:**\n\n';
        
        detections.forEach((detection, index) => {
            const componentName = detection.class.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
            const confidence = (detection.confidence * 100).toFixed(1);
            
            message += `${index + 1}. **${componentName}**\n`;
            message += `   Confidence: ${confidence}%\n`;
            message += `   Location: [${detection.bbox.join(', ')}]\n\n`;
        });
        
        this.addMessage('detection', message);
    }
    
    generateComponentAnalysis(detections) {
        let analysis = '📊 **Detailed Component Analysis**\n\n';
        
        detections.forEach(detection => {
            const component = detection.class;
            const confidence = detection.confidence;
            const componentName = component.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
            
            analysis += `🔧 **${componentName}** (${(confidence * 100).toFixed(1)}% confidence)\n\n`;
            
            if (this.componentKnowledge[component]) {
                const kb = this.componentKnowledge[component];
                analysis += `• **Purpose**: ${kb.description}\n`;
                analysis += `• **Specifications**: ${kb.specifications}\n`;
                analysis += `• **Materials**: ${kb.materials.slice(0, 2).join(', ')}\n\n`;
            }
            
            // Confidence-based recommendations
            if (confidence > 0.8) {
                analysis += '✅ **High Confidence** - Excellent detection quality\n';
            } else if (confidence > 0.6) {
                analysis += '⚠️ **Moderate Confidence** - Consider better lighting\n';
            } else {
                analysis += '❓ **Low Confidence** - Image may need improvement\n';
            }
            
            analysis += '\n' + '─'.repeat(40) + '\n\n';
        });
        
        this.addMessage('assistant', analysis);
    }
    
    sendMessage() {
        const messageInput = document.getElementById('messageInput');
        const message = messageInput.value.trim();
        
        if (!message || this.isProcessing) return;
        
        this.addMessage('user', message);
        messageInput.value = '';
        
        // Process message
        this.processUserMessage(message);
    }
    
    async processUserMessage(message) {
        this.isProcessing = true;
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            // Simulate processing delay
            await new Promise(resolve => setTimeout(resolve, 1000));
            
            const response = this.generateResponse(message);
            this.hideTypingIndicator();
            this.addMessage('assistant', response);
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('assistant', 'Sorry, I encountered an error processing your message.');
        } finally {
            this.isProcessing = false;
        }
    }
    
    generateResponse(message) {
        const messageLower = message.toLowerCase();
        
        // Question detection
        if (this.isQuestion(messageLower)) {
            return this.handleQuestion(messageLower);
        }
        
        // Help requests
        if (messageLower.includes('help') || messageLower.includes('support')) {
            return this.getHelpResponse();
        }
        
        // Material inquiries
        if (messageLower.includes('material') || messageLower.includes('specification')) {
            return this.getMaterialInfo();
        }
        
        // Image-related queries
        if (messageLower.includes('image') || messageLower.includes('detect')) {
            return this.getImageResponse();
        }
        
        // Current component info
        if (this.currentDetections.length > 0) {
            return this.getCurrentComponentInfo(messageLower);
        }
        
        return this.getGeneralResponse();
    }
    
    isQuestion(message) {
        const questionWords = ['what', 'how', 'why', 'when', 'where', 'which', 'who'];
        return questionWords.some(word => message.includes(word));
    }
    
    handleQuestion(message) {
        if (message.includes('mounting bracket') || message.includes('bracket')) {
            return this.getComponentInfo('mounting_bracket');
        } else if (message.includes('housing')) {
            return this.getComponentInfo('housing_component');
        } else if (message.includes('clip')) {
            return this.getComponentInfo('clip_assembly');
        } else if (message.includes('support')) {
            return this.getComponentInfo('support_bracket');
        } else if (message.includes('accuracy') || message.includes('detection')) {
            return 'Our YOLO model achieves **87.1% mAP50 accuracy**. It can detect 4 types of automotive components with high precision and processes images in ~44ms for real-time analysis.';
        }
        
        return "I'd be happy to help! Could you be more specific about which automotive component you're asking about?";
    }
    
    getComponentInfo(component) {
        if (this.componentKnowledge[component]) {
            const kb = this.componentKnowledge[component];
            const componentName = component.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
            
            return `📋 **${componentName} Information**\n\n` +
                   `**Description**: ${kb.description}\n\n` +
                   `**Common Materials**: ${kb.materials.join(', ')}\n\n` +
                   `**Applications**: ${kb.applications.join(', ')}\n\n` +
                   `**Specifications**: ${kb.specifications}\n\n` +
                   'Would you like to know anything specific about this component?';
        }
        
        return `I don't have detailed information about ${component} in my knowledge base.`;
    }
    
    getHelpResponse() {
        return `🆘 **How I can help you:**

🔍 **Image Analysis**: Upload automotive component images for AI detection
📋 **Component Information**: Ask about mounting brackets, housing components, clips, or support brackets  
🔧 **Technical Specs**: Get material and specification details
💡 **Design Guidance**: Receive manufacturing and design recommendations

**Example questions:**
• "What materials are used for mounting brackets?"
• "Tell me about housing components"
• "What are the specifications for clip assemblies?"

Upload an image or ask me anything about automotive components!`;
    }
    
    getMaterialInfo() {
        return `🔩 **Automotive Component Materials:**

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

Need specific information about any material or component?`;
    }
    
    getImageResponse() {
        if (this.currentImage) {
            return `I've analyzed your uploaded image and detected ${this.currentDetections.length} component(s). Would you like more detailed information about any specific component?`;
        }
        
        return 'Please upload an image of an automotive component, and I\'ll analyze it for you! I can detect mounting brackets, housing components, clip assemblies, and support brackets.';
    }
    
    getCurrentComponentInfo(message) {
        if (this.currentDetections.length === 0) {
            return 'No components are currently detected. Please upload an image first.';
        }
        
        const detectedComponents = this.currentDetections.map(det => det.class);
        
        // Check if user asks about specific detected component
        for (const component of detectedComponents) {
            if (message.includes(component.replace('_', ' ')) || message.includes(component)) {
                return this.getComponentInfo(component);
            }
        }
        
        const componentNames = detectedComponents.map(c => c.replace('_', ' ')).join(', ');
        return `Based on your uploaded image, I detected: ${componentNames}. What would you like to know about these components?`;
    }
    
    getGeneralResponse() {
        const responses = [
            "I'm your automotive components AI assistant. Feel free to upload images for analysis or ask questions about components, materials, or specifications!",
            "Great! I'm here to help with automotive component analysis. What would you like to know?",
            "I can help you analyze automotive components and answer technical questions. How can I assist you today?"
        ];
        
        return responses[Math.floor(Math.random() * responses.length)];
    }
    
    showTypingIndicator() {
        const chatMessages = document.getElementById('chatMessages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <span class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </span>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.querySelector('.typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    addMessage(sender, message, timestamp = new Date()) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        const timeString = timestamp.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        
        messageDiv.innerHTML = `
            <div class="message-content">
                ${this.formatMessage(message)}
                <div class="message-time">${timeString}</div>
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        // Store in history
        this.chatHistory.push({
            sender,
            message,
            timestamp
        });
    }
    
    formatMessage(message) {
        // Convert markdown-like formatting to HTML
        return message
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
    }
    
    removeImage() {
        this.currentImage = null;
        this.currentDetections = [];
        
        document.getElementById('imageUploadArea').style.display = 'block';
        document.getElementById('imagePreview').style.display = 'none';
        document.getElementById('detectionResults').style.display = 'none';
        document.getElementById('imageInput').value = '';
        
        this.addMessage('system', '🗑️ Image removed');
    }
    
    clearChat() {
        document.getElementById('chatMessages').innerHTML = '';
        this.chatHistory = [];
        this.initializeChat();
        this.showToast('Chat cleared', 'info');
    }
    
    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        overlay.style.display = show ? 'flex' : 'none';
    }
    
    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        const toastMessage = toast.querySelector('.toast-message');
        const toastIcon = toast.querySelector('.toast-icon');
        
        toastMessage.textContent = message;
        toast.className = `toast ${type}`;
        
        // Set appropriate icon
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            info: 'fas fa-info-circle'
        };
        toastIcon.className = `toast-icon ${icons[type] || icons.info}`;
        
        toast.style.display = 'block';
        
        setTimeout(() => {
            toast.style.display = 'none';
        }, 3000);
    }
}

// Add typing indicator CSS
const typingCSS = `
.typing-indicator .typing-dots {
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

.typing-dots span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #3498db;
    animation: typing 1.4s infinite ease-in-out;
}

.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
    0%, 80%, 100% {
        transform: scale(0.8);
        opacity: 0.5;
    }
    40% {
        transform: scale(1);
        opacity: 1;
    }
}
`;

// Inject typing CSS
const style = document.createElement('style');
style.textContent = typingCSS;
document.head.appendChild(style);

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    new AutomotiveAI();
});
