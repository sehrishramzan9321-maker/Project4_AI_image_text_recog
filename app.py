import os
import cv2
import numpy as np
from PIL import Image
import easyocr
from flask import Flask, request, render_template, redirect, url_for, flash
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flash messages

# Configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize EasyOCR reader (language = English)
reader = easyocr.Reader(['en'], gpu=False)  # Set gpu=True if you have CUDA

# ---------- Helper Functions ----------

def allowed_file(filename):
    """Check if the file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text(image_path):
    """
    Extract text from image using EasyOCR.
    Returns a string with all detected text.
    """
    result = reader.readtext(image_path, detail=0)  # detail=0 returns only text
    # result is a list of strings
    text = ' '.join(result) if result else ''
    return text

def calculate_brightness(image_path):
    """
    Calculate average brightness of the image.
    Returns brightness value (0-255) and a descriptive status.
    """
    img = cv2.imread(image_path)
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Mean pixel intensity
    brightness = np.mean(gray)
    return brightness

def count_words(text):
    """Count the number of words in the extracted text."""
    if not text:
        return 0
    # Split by whitespace and filter out empty strings
    words = text.split()
    return len(words)

def generate_suggestions(brightness, word_count, text):
    """
    Generate suggestions based on brightness and text detection.
    Returns a list of suggestion strings.
    """
    suggestions = []
    # Brightness suggestions
    if brightness < 80:
        suggestions.append('Image is too dark. Increase brightness or use better lighting.')
    elif brightness > 200:
        suggestions.append('Image is too bright. Reduce exposure or use softer lighting.')
    else:
        suggestions.append('Image brightness is good.')

    # Text detection suggestions
    if word_count == 0:
        suggestions.append('No readable text found. Try a clearer image with higher contrast.')
    elif word_count < 5:
        suggestions.append('Very few words detected. Upload a clearer image for better OCR.')
    else:
        suggestions.append('Text detected successfully.')

    # Additional suggestions based on text presence
    if text and len(text) > 0:
        suggestions.append('Consider using a higher resolution image for better accuracy.')
    return suggestions

# ---------- Routes ----------

@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')

@app.route('/logic')
def logic():
    """How it works page."""
    return render_template('logic.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload, process image, and show results."""
    if 'image' not in request.files:
        flash('No file part')
        return redirect(url_for('index'))

    file = request.files['image']

    if file.filename == '':
        flash('No selected file')
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        # Secure filename and save
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Check file size (optional)
        file_size = os.path.getsize(filepath)
        if file_size > MAX_FILE_SIZE:
            os.remove(filepath)
            flash('File size exceeds 16 MB limit.')
            return redirect(url_for('index'))

        # Perform analysis
        # 1. Extract text
        extracted_text = extract_text(filepath)

        # 2. Calculate brightness
        brightness = calculate_brightness(filepath)

        # 3. Count words
        word_count = count_words(extracted_text)

        # 4. Get image metadata (PIL)
        with Image.open(filepath) as img:
            width, height = img.size
            img_format = img.format if img.format else 'Unknown'

        # 5. Generate suggestions
        suggestions = generate_suggestions(brightness, word_count, extracted_text)

        # 6. Recognition Status (simple logic)
        if word_count > 0:
            recognition_status = 'Text Detected'
            status_icon = 'fas fa-check-circle'
            status_color = '#4CAF7A'
        else:
            recognition_status = 'No Text Found'
            status_icon = 'fas fa-times-circle'
            status_color = '#F8D7DA'  # blush pink

        # Prepare data for result page
        result_data = {
            'filename': filename,
            'filepath': filepath,
            'extracted_text': extracted_text if extracted_text else 'No text extracted.',
            'brightness': round(brightness, 2),
            'width': width,
            'height': height,
            'format': img_format,
            'file_size': f"{file_size / 1024:.2f} KB",
            'word_count': word_count,
            'suggestions': suggestions,
            'recognition_status': recognition_status,
            'status_icon': status_icon,
            'status_color': status_color
        }

        return render_template('result.html', data=result_data)

    else:
        flash('Invalid file type. Allowed: png, jpg, jpeg, bmp, webp')
        return redirect(url_for('index'))

# ---------- Run the app ----------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)