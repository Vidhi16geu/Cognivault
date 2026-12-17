// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const uploadCard = document.getElementById('uploadCard');
const browseLink = document.getElementById('browseLink');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const previewFilename = document.getElementById('previewFilename');
const closePreview = document.getElementById('closePreview');
const searchBtn = document.getElementById('searchBtn');
const loadingState = document.getElementById('loadingState');
const resultsSection = document.getElementById('resultsSection');
const resultsGrid = document.getElementById('resultsGrid');
const resultsCount = document.getElementById('resultsCount');
const errorState = document.getElementById('errorState');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');
const totalFiles = document.getElementById('totalFiles');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    setupEventListeners();
});

// Load database statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        if (data.total_files !== undefined) {
            totalFiles.textContent = data.total_files.toLocaleString();
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Setup event listeners
function setupEventListeners() {
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Browse link click
    browseLink.addEventListener('click', () => fileInput.click());
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Close preview
    closePreview.addEventListener('click', resetUpload);
    
    // Search button
    searchBtn.addEventListener('click', performSearch);
    
    // Retry button
    retryBtn.addEventListener('click', () => {
        hideError();
        resetUpload();
    });
}

// Handle file selection
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        processFile(file);
    }
}

// Handle drag over
function handleDragOver(e) {
    e.preventDefault();
    uploadCard.classList.add('drag-over');
}

// Handle drag leave
function handleDragLeave(e) {
    e.preventDefault();
    uploadCard.classList.remove('drag-over');
}

// Handle drop
function handleDrop(e) {
    e.preventDefault();
    uploadCard.classList.remove('drag-over');
    
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        processFile(file);
    } else {
        showError('Please upload a valid image file.');
    }
}

// Process uploaded file
function processFile(file) {
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp'];
    if (!validTypes.includes(file.type)) {
        showError('Invalid file type. Please upload an image file (JPG, PNG, GIF, BMP, WEBP).');
        return;
    }
    
    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showError('File size too large. Maximum size is 16MB.');
        return;
    }
    
    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        previewFilename.textContent = file.name;
        uploadCard.style.display = 'none';
        previewSection.style.display = 'block';
        hideError();
        hideResults();
    };
    reader.readAsDataURL(file);
    
    // Store file for search
    searchBtn.dataset.file = file;
}

// Reset upload
function resetUpload() {
    fileInput.value = '';
    uploadCard.style.display = 'block';
    previewSection.style.display = 'none';
    hideLoading();
    hideResults();
    hideError();
    delete searchBtn.dataset.file;
}

// Perform similarity search
async function performSearch() {
    const file = searchBtn.dataset.file;
    if (!file) {
        showError('Please upload an image first.');
        return;
    }
    
    // Show loading state
    showLoading();
    hideResults();
    hideError();
    searchBtn.disabled = true;
    
    try {
        // Create form data
        const formData = new FormData();
        formData.append('file', file);
        
        // Send request
        const response = await fetch('/api/search', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Search failed');
        }
        
        if (data.success && data.results) {
            displayResults(data);
        } else {
            throw new Error('No results returned');
        }
        
    } catch (error) {
        console.error('Search error:', error);
        showError(error.message || 'An error occurred during search. Please try again.');
    } finally {
        hideLoading();
        searchBtn.disabled = false;
    }
}

// Display search results
function displayResults(data) {
    resultsCount.textContent = `Found ${data.count} similar item${data.count !== 1 ? 's' : ''}`;
    resultsGrid.innerHTML = '';
    
    if (data.results.length === 0) {
        showError('No similar items found in the database.');
        return;
    }
    
    data.results.forEach((result, index) => {
        const card = createResultCard(result, index + 1);
        resultsGrid.appendChild(card);
    });
    
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Create result card
function createResultCard(result, rank) {
    const card = document.createElement('div');
    card.className = 'result-card';
    
    const typeBadge = document.createElement('div');
    typeBadge.className = 'result-type';
    typeBadge.textContent = result.type || 'Unknown';
    
    const filename = document.createElement('div');
    filename.className = 'result-filename';
    filename.textContent = result.filename;
    
    const date = document.createElement('div');
    date.className = 'result-date';
    date.textContent = result.uploaded_at || 'Date not available';
    
    card.appendChild(typeBadge);
    card.appendChild(filename);
    card.appendChild(date);
    
    return card;
}

// Show/hide functions
function showLoading() {
    loadingState.style.display = 'block';
    previewSection.style.display = 'none';
}

function hideLoading() {
    loadingState.style.display = 'none';
    previewSection.style.display = 'block';
}

function hideResults() {
    resultsSection.style.display = 'none';
}

function showError(message) {
    errorMessage.textContent = message;
    errorState.style.display = 'block';
    hideLoading();
    hideResults();
}

function hideError() {
    errorState.style.display = 'none';
}

