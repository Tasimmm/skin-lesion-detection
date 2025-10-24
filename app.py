from flask import Flask, render_template, request, jsonify, send_file, session
import os
import numpy as np
from PIL import Image
import cv2
import base64
from io import BytesIO
import sqlite3
from datetime import datetime
import uuid
import json
from predict_and_score import SkinLesionPredictor
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import pandas as pd

app = Flask(__name__)
app.secret_key = 'skin_lesion_detector_secret_key'

# Initialize predictor
predictor = SkinLesionPredictor()

# Database setup
def init_db():
    """Initialize SQLite database"""
    conn = sqlite3.connect('skin_lesions.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id TEXT PRIMARY KEY,
            patient_id TEXT,
            timestamp DATETIME,
            predicted_class TEXT,
            class_name TEXT,
            confidence REAL,
            severity TEXT,
            image_path TEXT,
            notes TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_prediction_to_db(prediction_data):
    """Save prediction to database"""
    conn = sqlite3.connect('skin_lesions.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (id, patient_id, timestamp, predicted_class, class_name, 
                               confidence, severity, image_path, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        prediction_data['id'],
        prediction_data.get('patient_id', 'Anonymous'),
        prediction_data['timestamp'],
        prediction_data['predicted_class'],
        prediction_data['class_name'],
        prediction_data['confidence'],
        prediction_data['severity'],
        prediction_data.get('image_path', ''),
        prediction_data.get('notes', '')
    ))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict_image():
    """Handle image upload and prediction"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        upload_dir = 'static/uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = os.path.join(upload_dir, filename)
        file.save(file_path)
        
        # Make prediction
        predicted_class, class_name, confidence, severity = predictor.predict(file_path)
        
        if predicted_class is None:
            return jsonify({'error': 'Prediction failed'}), 500
        
        # Get all probabilities
        all_results = predictor.predict_with_all_probabilities(file_path)
        
        # Generate prediction ID
        prediction_id = str(uuid.uuid4())
        
        # Prepare response data
        result = {
            'id': prediction_id,
            'predicted_class': predicted_class,
            'class_name': class_name,
            'confidence': confidence,
            'severity': severity,
            'image_path': file_path.replace('static/', ''),
            'all_results': all_results,
            'timestamp': datetime.now().isoformat()
        }
        
        # Save to database
        prediction_data = {
            'id': prediction_id,
            'patient_id': request.form.get('patient_id', 'Anonymous'),
            'timestamp': datetime.now(),
            'predicted_class': predicted_class,
            'class_name': class_name,
            'confidence': confidence,
            'severity': severity,
            'image_path': file_path,
            'notes': request.form.get('notes', '')
        }
        save_prediction_to_db(prediction_data)
        
        # Store in session for report generation
        session['last_prediction'] = result
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in predict_image: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/generate_report/<prediction_id>')
def generate_report(prediction_id):
    """Generate PDF report"""
    try:
        # Get prediction from database
        conn = sqlite3.connect('skin_lesions.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM predictions WHERE id = ?', (prediction_id,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return jsonify({'error': 'Prediction not found'}), 404
        
        # Create PDF
        report_dir = 'static/reports'
        os.makedirs(report_dir, exist_ok=True)
        
        filename = f"skin_lesion_report_{prediction_id[:8]}.pdf"
        file_path = os.path.join(report_dir, filename)
        
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.darkblue
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Skin Lesion Analysis Report", title_style))
        story.append(Spacer(1, 20))
        
        # Patient Information
        story.append(Paragraph("Patient Information", styles['Heading2']))
        patient_data = [
            ['Patient ID:', result[1] or 'Anonymous'],
            ['Analysis Date:', result[2][:19]],
            ['Report ID:', result[0][:8]]
        ]
        patient_table = Table(patient_data, colWidths=[2*72, 4*72])
        patient_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey)
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 20))
        
        # Analysis Results
        story.append(Paragraph("Analysis Results", styles['Heading2']))
        
        severity_color = colors.red if result[6] == 'HIGH' else colors.orange if result[6] == 'MEDIUM' else colors.green
        
        results_data = [
            ['Predicted Lesion Type:', result[4]],
            ['Medical Code:', result[3]],
            ['Confidence Level:', f"{result[5]:.1%}"],
            ['Risk Assessment:', result[6]]
        ]
        
        results_table = Table(results_data, colWidths=[2.5*72, 3.5*72])
        table_style = TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('BACKGROUND', (1, 3), (1, 3), severity_color),
            ('TEXTCOLOR', (1, 3), (1, 3), colors.white if result[6] == 'HIGH' else colors.black)
        ])
        results_table.setStyle(table_style)
        story.append(results_table)
        story.append(Spacer(1, 20))
        
        # Recommendations
        story.append(Paragraph("Recommendations", styles['Heading2']))
        
        if result[6] == 'HIGH':
            recommendation = """
            <b>URGENT:</b> This analysis suggests a potentially malignant lesion. 
            Please consult with a dermatologist immediately for professional evaluation 
            and potential biopsy.
            """
        elif result[6] == 'MEDIUM':
            recommendation = """
            <b>MODERATE:</b> This lesion shows characteristics that warrant medical attention. 
            Please schedule an appointment with a dermatologist for professional evaluation 
            within the next few weeks.
            """
        else:
            recommendation = """
            <b>LOW RISK:</b> This lesion appears benign based on the analysis. 
            However, continue to monitor for changes and consult a healthcare provider 
            if you notice any modifications in size, color, or texture.
            """
        
        story.append(Paragraph(recommendation, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Disclaimer
        story.append(Paragraph("Important Disclaimer", styles['Heading3']))
        disclaimer = """
        This report is generated by an AI system for educational and screening purposes only. 
        It should not be considered as a medical diagnosis or substitute for professional medical advice. 
        Always consult with qualified healthcare professionals for proper diagnosis and treatment.
        """
        story.append(Paragraph(disclaimer, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return send_file(file_path, as_attachment=True, download_name=filename)
        
    except Exception as e:
        print(f"Error generating report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/chatbot', methods=['POST'])
def chatbot():
    """Simple rule-based chatbot"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').lower()
        
        # Simple rule-based responses
        if 'hello' in user_message or 'hi' in user_message:
            response = "Hello! I'm here to help you understand skin lesion analysis. What would you like to know?"
        
        elif 'melanoma' in user_message:
            response = """Melanoma is the most serious type of skin cancer. It develops in melanocytes (pigment-producing cells). 
            Key warning signs include asymmetry, irregular borders, color variations, diameter >6mm, and evolution over time (ABCDE rule)."""
        
        elif 'basal cell' in user_message or 'bcc' in user_message:
            response = """Basal Cell Carcinoma (BCC) is the most common type of skin cancer but rarely spreads to other parts of the body. 
            It often appears as a pearly or waxy bump, or a flat, flesh-colored or brown scar-like lesion."""
        
        elif 'nevus' in user_message or 'nevi' in user_message or 'mole' in user_message:
            response = """Melanocytic nevi (moles) are usually benign growths of melanocytes. Most people have 10-40 moles. 
            Monitor for changes using the ABCDE rule: Asymmetry, Border, Color, Diameter, Evolution."""
        
        elif 'keratosis' in user_message:
            response = """Keratoses can be benign (seborrheic keratosis) or precancerous (actinic keratosis). 
            Actinic keratoses are caused by sun damage and may develop into skin cancer if untreated."""
        
        elif 'severity' in user_message or 'risk' in user_message:
            response = """Our system categorizes lesions into three risk levels:
            • HIGH: Potentially malignant lesions requiring immediate medical attention
            • MEDIUM: Lesions needing medical evaluation within weeks  
            • LOW: Benign-appearing lesions requiring monitoring"""
        
        elif 'accuracy' in user_message or 'reliable' in user_message:
            response = """This AI system is trained on dermatological images but should never replace professional medical diagnosis. 
            Always consult a dermatologist for proper evaluation, especially for suspicious lesions."""
        
        elif 'dataset' in user_message or 'ham10000' in user_message:
            response = """This system is trained on the HAM10000 dataset, which contains 10,015 dermatoscopic images 
            representing 7 different types of skin lesions. It's a widely used dataset in dermatological AI research."""
        
        elif 'how' in user_message and ('work' in user_message or 'predict' in user_message):
            response = """The system uses a Convolutional Neural Network (CNN) trained on thousands of dermatological images. 
            It analyzes patterns in color, texture, and structure to classify lesions into one of 7 categories."""
        
        elif 'treatment' in user_message:
            response = """Treatment depends on the type and stage of lesion. This system only provides screening - 
            please consult a dermatologist for treatment options. Early detection significantly improves outcomes."""
        
        elif 'prevention' in user_message:
            response = """Skin cancer prevention tips: Use sunscreen (SPF 30+), avoid peak sun hours, wear protective clothing, 
            avoid tanning beds, perform regular self-examinations, and get professional skin checks annually."""
        
        else:
            response = """I can help you with information about:
            • Different types of skin lesions (melanoma, basal cell carcinoma, etc.)
            • How this AI system works
            • Risk levels and severity assessment
            • Prevention tips
            • When to see a dermatologist
            
            What would you like to know more about?"""
        
        return jsonify({'response': response})
        
    except Exception as e:
        print(f"Error in chatbot: {e}")
        return jsonify({'error': 'Sorry, I encountered an error. Please try again.'}), 500

@app.route('/history')
def prediction_history():
    """Get prediction history"""
    try:
        conn = sqlite3.connect('skin_lesions.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, patient_id, timestamp, class_name, confidence, severity, predicted_class
            FROM predictions ORDER BY timestamp DESC LIMIT 50
        ''')
        results = cursor.fetchall()
        conn.close()
        
        history = []
        for result in results:
            history.append({
                'id': result[0],
                'patient_id': result[1],
                'timestamp': result[2],
                'class_name': result[3],
                'confidence': result[4],
                'severity': result[5],
                'predicted_class': result[6] if len(result) > 6 else None
            })
        
        return jsonify({'history': history})
        
    except Exception as e:
        print(f"Error getting history: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Create necessary directories
    os.makedirs('static/uploads', exist_ok=True)
    os.makedirs('static/reports', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    
    print("Starting Skin Lesion Detection System...")
    print("Access the web interface at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)