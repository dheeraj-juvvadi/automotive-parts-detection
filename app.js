const express = require('express');
const path = require('path');
const bodyParser = require('body-parser');
const multer = require('multer');
const upload = multer({ dest: 'uploads/' });

const app = express();
const PORT = 3000;

// Serve static files (e.g., index.html, style.css, script.js)
app.use(express.static(path.join(__dirname)));

// Middleware
app.use(bodyParser.json());

// Default route
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

// Endpoint for image analysis
app.post('/analyze', upload.single('image'), (req, res) => {
  const imagePath = req.file.path;
  console.log(`Analyzing image: ${imagePath}`);
  // Simulate analysis result
  const result = {
    component: 'mounting_bracket',
    confidence: '76.6%',
    size: '76608 pixels',
    location: 'center (692, 319)'
  };
  res.json(result);
});

// Endpoint for chat responses
app.post('/chat', (req, res) => {
  const userMessage = req.body.message;
  console.log(`User message: ${userMessage}`);
  // Simulate chat response
  const response = `You asked about: ${userMessage}`;
  res.json({ response });
});

app.listen(PORT, () => {
  console.log(`🚀 Front-end server running at http://localhost:${PORT}`);
});
