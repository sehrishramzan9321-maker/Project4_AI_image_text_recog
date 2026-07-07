// ===== DOM Elements =====
const fileInput = document.getElementById('fileInput');
const dropZone = document.getElementById('dropZone');
const previewContainer = document.getElementById('previewContainer');
const imagePreview = document.getElementById('imagePreview');
const removePreviewBtn = document.getElementById('removePreview');
const uploadForm = document.getElementById('uploadForm');
const analyzeBtn = document.getElementById('analyzeBtn');
const loadingSpinner = document.getElementById('loadingSpinner');
const navToggle = document.getElementById('navToggle');
const navMenu = document.getElementById('navMenu');

// ===== Image Preview =====
fileInput.addEventListener('change', function(e) {
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(ev) {
            imagePreview.src = ev.target.result;
            previewContainer.style.display = 'block';
            // Hide drop-zone content (optional)
            document.querySelector('.drop-zone-content').style.display = 'none';
        };
        reader.readAsDataURL(file);
    }
});

// ===== Remove Preview =====
removePreviewBtn.addEventListener('click', function() {
    fileInput.value = '';
    previewContainer.style.display = 'none';
    document.querySelector('.drop-zone-content').style.display = 'flex';
    imagePreview.src = '#';
});

// ===== Drag & Drop =====
dropZone.addEventListener('dragover', function(e) {
    e.preventDefault();
    this.classList.add('dragover');
});

dropZone.addEventListener('dragleave', function(e) {
    e.preventDefault();
    this.classList.remove('dragover');
});

dropZone.addEventListener('drop', function(e) {
    e.preventDefault();
    this.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        fileInput.files = files;
        // Trigger change event manually
        const event = new Event('change', { bubbles: true });
        fileInput.dispatchEvent(event);
    }
});

// ===== Form Validation & Loading =====
uploadForm.addEventListener('submit', function(e) {
    const file = fileInput.files[0];
    if (!file) {
        e.preventDefault();
        alert('Please select an image first.');
        return;
    }
    // Show loading spinner and disable button
    loadingSpinner.style.display = 'flex';
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
});

// ===== Smooth Scrolling for Navigation Links =====
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        const targetId = this.getAttribute('href');
        if (targetId === '#') return;
        const targetElement = document.querySelector(targetId);
        if (targetElement) {
            e.preventDefault();
            targetElement.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// ===== Mobile Nav Toggle =====
navToggle.addEventListener('click', function() {
    navMenu.classList.toggle('active');
});

// Close nav when a link is clicked
document.querySelectorAll('.nav-menu a').forEach(link => {
    link.addEventListener('click', () => {
        navMenu.classList.remove('active');
    });
});

// ===== Simple Animation on Load (optional) =====
document.addEventListener('DOMContentLoaded', function() {
    // Add fade-in effect to cards
    const cards = document.querySelectorAll('.glass-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 100 + index * 80);
    });
});