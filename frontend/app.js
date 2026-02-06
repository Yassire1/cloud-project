// const API_URL = 'http://localhost:8000';
const API_URL = 'https://api-app.lemonfield-dd448472.eastus2.azurecontainerapps.io'; 

// State
let selectedFile = null;

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const attachBtn = document.getElementById('attachBtn');
const fileInput = document.getElementById('fileInput');
const filePreview = document.getElementById('filePreview');
const fileName = document.getElementById('fileName');
const removeFile = document.getElementById('removeFile');

// Event Listeners
sendBtn.addEventListener('click', handleSend);
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSend();
    }
});
attachBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleFileSelect);
removeFile.addEventListener('click', clearFile);

// File Selection
function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        const file = files[0];
        
        // Validate file type
        const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
        if (!allowedTypes.includes(file.type)) {
            addMessage('Please upload a PDF, JPG, or PNG file.', 'error');
            return;
        }
        
        // Validate file size (max 10MB)
        if (file.size > 10 * 1024 * 1024) {
            addMessage('File size must be less than 10MB.', 'error');
            return;
        }
        
        selectedFile = file;
        fileName.textContent = file.name;
        filePreview.style.display = 'flex';
    }
}

function clearFile() {
    selectedFile = null;
    fileInput.value = '';
    filePreview.style.display = 'none';
}

// Send Message/File
async function handleSend() {
    const message = messageInput.value.trim();
    
    if (!message && !selectedFile) {
        return;
    }
    
    // Display user message
    if (message) {
        addMessage(message, 'user');
    }
    
    if (selectedFile) {
        addMessage(`📎 ${selectedFile.name}`, 'user');
    }
    
    messageInput.value = '';
    
    // Show loading
    const loadingId = addMessage('Processing...', 'loading');
    
    try {
        if (selectedFile) {
            // Upload file for explanation
            await handleFileUpload(loadingId);
        } else {
            // Text-only question
            await handleTextQuestion(message, loadingId);
        }
    } catch (error) {
        removeMessage(loadingId);
        addMessage(`Error: ${error.message}`, 'error');
    }
}

// Handle File Upload
async function handleFileUpload(loadingId) {
    try {
        const formData = new FormData();
        formData.append('file', selectedFile);
        
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const data = await response.json();
        
        // Remove loading message
        removeMessage(loadingId);
        
        // Show explanation
        addMessage(data.explanation, 'bot');
        
        // Clear file
        clearFile();
        
    } catch (error) {
        removeMessage(loadingId);
        throw error;
    }
}

// Handle Text Question
async function handleTextQuestion(question, loadingId) {
    try {
        const response = await fetch(`${API_URL}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question: question })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to get answer');
        }
        
        const data = await response.json();
        
        // Remove loading message
        removeMessage(loadingId);
        
        // Show answer
        addMessage(data.answer, 'bot');
        
    } catch (error) {
        removeMessage(loadingId);
        throw error;
    }
}

// Add Message to Chat
function addMessage(text, type) {
    const messageId = `msg-${Date.now()}`;
    const messageDiv = document.createElement('div');
    messageDiv.id = messageId;
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (type === 'loading') {
        contentDiv.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';
    } else {
        contentDiv.textContent = text;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageId;
}

// Remove Message
function removeMessage(messageId) {
    const message = document.getElementById(messageId);
    if (message) {
        message.remove();
    }
}
