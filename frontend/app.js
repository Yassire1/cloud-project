// Configuration
const API_URL = 'http://localhost:8000';

// State
let authToken = null;

// DOM Elements
const loginSection = document.getElementById('loginSection');
const uploadSection = document.getElementById('uploadSection');
const loginForm = document.getElementById('loginForm');
const logoutBtn = document.getElementById('logoutBtn');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const loadingSection = document.getElementById('loadingSection');
const resultSection = document.getElementById('resultSection');
const explanationText = document.getElementById('explanationText');
const extractedText = document.getElementById('extractedText');
const uploadAnotherBtn = document.getElementById('uploadAnotherBtn');
const loginError = document.getElementById('loginError');
const uploadError = document.getElementById('uploadError');

// Event Listeners
loginForm.addEventListener('submit', handleLogin);
logoutBtn.addEventListener('click', handleLogout);
uploadArea.addEventListener('click', () => fileInput.click());
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('drop', handleDrop);
fileInput.addEventListener('change', handleFileSelect);
uploadAnotherBtn.addEventListener('click', resetUpload);

// Login Handler
async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    loginError.style.display = 'none';
    
    try {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);
        
        const response = await fetch(`${API_URL}/token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData
        });
        
        if (!response.ok) {
            throw new Error('Invalid credentials');
        }
        
        const data = await response.json();
        authToken = data.access_token;
        
        // Show upload section
        loginSection.style.display = 'none';
        uploadSection.style.display = 'block';
        
    } catch (error) {
        loginError.textContent = 'Login failed. Please check your credentials.';
        loginError.style.display = 'block';
    }
}

// Logout Handler
function handleLogout() {
    authToken = null;
    uploadSection.style.display = 'none';
    loginSection.style.display = 'block';
    resetUpload();
}

// File Upload Handlers
function handleDragOver(e) {
    e.preventDefault();
    uploadArea.style.borderColor = '#667eea';
    uploadArea.style.background = '#f7fafc';
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.style.borderColor = '#cbd5e0';
    uploadArea.style.background = '';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

async function handleFile(file) {
    // Validate file type
    const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
    if (!allowedTypes.includes(file.type)) {
        showError('Please upload a PDF, JPG, or PNG file.');
        return;
    }
    
    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        showError('File size must be less than 10MB.');
        return;
    }
    
    // Show loading
    uploadArea.style.display = 'none';
    uploadError.style.display = 'none';
    loadingSection.style.display = 'block';
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`
            },
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const data = await response.json();
        
        // Show results
        loadingSection.style.display = 'none';
        resultSection.style.display = 'block';
        explanationText.textContent = data.explanation;
        extractedText.textContent = data.extracted_text;
        
    } catch (error) {
        loadingSection.style.display = 'none';
        uploadArea.style.display = 'block';
        showError(error.message);
    }
}

function showError(message) {
    uploadError.textContent = message;
    uploadError.style.display = 'block';
}

function resetUpload() {
    uploadArea.style.display = 'block';
    loadingSection.style.display = 'none';
    resultSection.style.display = 'none';
    uploadError.style.display = 'none';
    fileInput.value = '';
}
