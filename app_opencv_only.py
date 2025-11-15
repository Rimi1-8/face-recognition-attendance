"""
Simplified Face Recognition Attendance System using OpenCV only
This version works without dlib/face_recognition for easier Windows installation
"""
import os
import json
import cv2
import numpy as np
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import threading
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['KNOWN_STUDENTS_FOLDER'] = 'known_students'
app.config['ENCODINGS_FILE'] = 'encodings/student_encodings_opencv.json'
app.config['REPORTS_FOLDER'] = 'reports'
app.config['UNKNOWN_FACES_FOLDER'] = 'unknown_faces'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Email configurations
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME') or 'your-email@gmail.com'
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD') or 'your-app-password'
app.config['MAIL_DEFAULT_SENDER'] = 'Face Recognition Attendance System'

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Ensure required directories exist
for folder in [app.config['UPLOAD_FOLDER'], app.config['KNOWN_STUDENTS_FOLDER'], 
               'encodings', app.config['REPORTS_FOLDER'], app.config['UNKNOWN_FACES_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# Load OpenCV face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
recognizer = cv2.face.LBPHFaceRecognizer_create()

def allowed_file(filename):
    """Check if file has an allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_encodings():
    """Load face encodings from JSON file"""
    if os.path.exists(app.config['ENCODINGS_FILE']):
        with open(app.config['ENCODINGS_FILE'], 'r') as f:
            return json.load(f)
    return {}

def save_encodings(encodings):
    """Save face encodings to JSON file"""
    with open(app.config['ENCODINGS_FILE'], 'w') as f:
        json.dump(encodings, f, indent=2)

def send_async_email(email_config, to_emails, subject, body_text, body_html=None, attachment_path=None):
    """Send email asynchronously using smtplib"""
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = email_config['username']
        msg['To'] = ', '.join(to_emails) if isinstance(to_emails, list) else to_emails
        msg['Subject'] = subject
        
        # Attach text and HTML body
        msg.attach(MIMEText(body_text, 'plain'))
        if body_html:
            msg.attach(MIMEText(body_html, 'html'))
        
        # Attach file if provided
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {os.path.basename(attachment_path)}'
                )
                msg.attach(part)
        
        # Send email
        with smtplib.SMTP(email_config['server'], email_config['port']) as server:
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
        
        print(f"✅ Email sent successfully to {msg['To']}")
    except Exception as e:
        print(f"❌ Email error: {e}")

def send_email(subject, recipients, body, html=None, attachment_path=None):
    """Send email with optional attachment"""
    email_config = {
        'server': app.config['MAIL_SERVER'],
        'port': app.config['MAIL_PORT'],
        'username': app.config['MAIL_USERNAME'],
        'password': app.config['MAIL_PASSWORD']
    }
    
    # Send email in background thread
    thread = threading.Thread(
        target=send_async_email,
        args=(email_config, recipients, subject, body, html, attachment_path)
    )
    thread.start()

def send_show_cause_emails(absent_students, student_encodings, attendance_date):
    """Send show cause emails to all absent students"""
    try:
        for student_name in absent_students:
            student_data = student_encodings.get(student_name, {})
            student_email = student_data.get('email', '').strip()
            
            if student_email and '@' in student_email:
                # Create email content
                subject = f"Show Cause Notice - Absence on {attendance_date}"
                
                body_text = f"""Dear {student_name},

This is to inform you that you were marked ABSENT on {attendance_date}.

As per the attendance policy, you are required to provide a valid reason for your absence.

Please submit your explanation to the concerned authority within 48 hours.

Regards,
Face Recognition Attendance System"""

                body_html = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; padding: 20px;">
                        <div style="max-width: 600px; margin: 0 auto; border: 1px solid #ddd; padding: 20px; border-radius: 10px;">
                            <h2 style="color: #d9534f;">Show Cause Notice</h2>
                            <p>Dear <strong>{student_name}</strong>,</p>
                            <p>This is to inform you that you were marked <strong style="color: #d9534f;">ABSENT</strong> on <strong>{attendance_date}</strong>.</p>
                            <p>As per the attendance policy, you are required to provide a valid reason for your absence.</p>
                            <p><strong>Action Required:</strong> Please submit your explanation to the concerned authority within 48 hours.</p>
                            <hr style="margin: 20px 0; border: none; border-top: 1px solid #ddd;">
                            <p style="color: #666; font-size: 12px;">
                                This is an automated message from the Face Recognition Attendance System.
                            </p>
                        </div>
                    </body>
                </html>
                """
                
                # Send email
                send_email(subject, [student_email], body_text, body_html)
                print(f"📧 Show cause email sent to {student_name} ({student_email})")
            else:
                print(f"⚠️ No valid email found for {student_name}")
    
    except Exception as e:
        print(f"❌ Error sending show cause emails: {e}")

def train_recognizer():
    """Train the face recognizer with all known students"""
    global recognizer
    
    encodings = load_encodings()
    if not encodings:
        return False
    
    faces = []
    labels = []
    label_map = {}
    
    for idx, (name, data) in enumerate(encodings.items()):
        label_map[idx] = name
        image_path = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], f"{name}.jpg")
        if os.path.exists(image_path):
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is not None:
                gray = cv2.equalizeHist(img)
                face = cv2.resize(gray, (200, 200))
                faces.append(face)
                labels.append(idx)
    
    if faces:
        recognizer.train(faces, np.array(labels))
        # Save recognizer model
        recognizer.save('encodings/face_recognizer.yml')
        # Save label map
        with open('encodings/label_map.json', 'w') as f:
            json.dump(label_map, f)
        return True
    return False

def encode_face(image_path, student_name):
    """Generate face encoding from an image file"""
    try:
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            # Save image info
            return {"image": f"{student_name}.jpg", "detected": True}
        else:
            return None
    except Exception as e:
        print(f"Error encoding face: {e}")
        return None

def recognize_faces(image_path, known_encodings):
    """Recognize faces in an uploaded image"""
    global recognizer
    
    try:
        # Train recognizer if not already trained
        if not os.path.exists('encodings/label_map.json'):
            success = train_recognizer()
            if not success:
                return [], [], []
        
        # Load the trained recognizer model
        if os.path.exists('encodings/face_recognizer.yml'):
            recognizer.read('encodings/face_recognizer.yml')
        else:
            # Train and save if model doesn't exist
            success = train_recognizer()
            if success:
                recognizer.save('encodings/face_recognizer.yml')
            else:
                return [], [], []
        
        # Load label map
        with open('encodings/label_map.json', 'r') as f:
            label_map = json.load(f)
        
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        recognized_names = []
        unknown_faces_data = []
        
        for idx, (x, y, w, h) in enumerate(faces):
            face_roi = gray[y:y+h, x:x+w]
            face_roi_resized = cv2.resize(face_roi, (200, 200))
            
            try:
                label, confidence = recognizer.predict(face_roi_resized)
                
                # Lower confidence value means better match
                if confidence < 100:  # Adjust threshold as needed
                    name = label_map.get(str(label), "Unknown")
                    recognized_names.append(name)
                else:
                    recognized_names.append("Unknown")
                    # Save unknown face crop
                    face_crop = img[y:y+h, x:x+w]
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    unknown_filename = f"unknown_{timestamp}_{idx}.jpg"
                    unknown_path = os.path.join(app.config['UNKNOWN_FACES_FOLDER'], unknown_filename)
                    cv2.imwrite(unknown_path, face_crop)
                    unknown_faces_data.append({
                        'filename': unknown_filename,
                        'index': idx
                    })
            except:
                recognized_names.append("Unknown")
                # Save unknown face crop
                face_crop = img[y:y+h, x:x+w]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                unknown_filename = f"unknown_{timestamp}_{idx}.jpg"
                unknown_path = os.path.join(app.config['UNKNOWN_FACES_FOLDER'], unknown_filename)
                cv2.imwrite(unknown_path, face_crop)
                unknown_faces_data.append({
                    'filename': unknown_filename,
                    'index': idx
                })
        
        return recognized_names, faces, unknown_faces_data
    except Exception as e:
        print(f"Error recognizing faces: {e}")
        return [], [], []

def generate_attendance_report(present_students, absent_students):
    """Generate Excel attendance report"""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"attendance_{timestamp}.xlsx"
    filepath = os.path.join(app.config['REPORTS_FOLDER'], filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Report"
    
    ws['A1'] = "Face Recognition Attendance Report (OpenCV)"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:C1')
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws['A2'] = f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws.merge_cells('A2:C2')
    ws['A2'].alignment = Alignment(horizontal='center')
    
    ws['A4'] = "Present Students"
    ws['A4'].font = Font(bold=True, size=12)
    ws['A4'].fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
    
    row = 5
    ws['A5'] = "Sr. No."
    ws['B5'] = "Student Name"
    ws['C5'] = "Status"
    
    for col in ['A5', 'B5', 'C5']:
        ws[col].font = Font(bold=True)
        ws[col].fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
    
    for idx, student in enumerate(present_students, 1):
        row += 1
        ws[f'A{row}'] = idx
        ws[f'B{row}'] = student
        ws[f'C{row}'] = "Present"
        ws[f'C{row}'].fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
    
    row += 2
    ws[f'A{row}'] = "Absent Students"
    ws[f'A{row}'].font = Font(bold=True, size=12)
    ws[f'A{row}'].fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
    
    row += 1
    ws[f'A{row}'] = "Sr. No."
    ws[f'B{row}'] = "Student Name"
    ws[f'C{row}'] = "Status"
    
    for col in ['A', 'B', 'C']:
        ws[f'{col}{row}'].font = Font(bold=True)
        ws[f'{col}{row}'].fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
    
    for idx, student in enumerate(absent_students, 1):
        row += 1
        ws[f'A{row}'] = idx
        ws[f'B{row}'] = student
        ws[f'C{row}'] = "Absent"
        ws[f'C{row}'].fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
    
    ws.column_dimensions['A'].width = 10
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 15
    
    wb.save(filepath)
    return filename

@app.route('/')
def index():
    """Home page"""
    encodings = load_encodings()
    total_students = len(encodings)
    return render_template('index.html', total_students=total_students)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload attendance photo and mark attendance"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file uploaded', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            known_encodings = load_encodings()
            
            if not known_encodings:
                flash('No students registered yet. Please add students first.', 'warning')
                return redirect(url_for('admin_add_student'))
            
            recognized_names, face_locations, unknown_faces_data = recognize_faces(filepath, known_encodings)
            
            # Count unknown faces
            unknown_count = recognized_names.count("Unknown")
            
            # Get unique recognized names (excluding Unknown)
            recognized_names = list(set([name for name in recognized_names if name != "Unknown"]))
            
            all_students = list(known_encodings.keys())
            present_students = recognized_names
            absent_students = [student for student in all_students if student not in present_students]
            
            report_filename = generate_attendance_report(present_students, absent_students)
            
            # Send show cause emails to absent students
            if absent_students:
                attendance_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
                send_show_cause_emails(absent_students, known_encodings, attendance_date)
                print(f"📧 Show cause emails initiated for {len(absent_students)} absent student(s)")
            
            # Show message about unknown faces if any detected
            if unknown_count > 0:
                flash(f'Attendance marked! {len(present_students)} present, {len(absent_students)} absent. {unknown_count} unknown face(s) detected!', 'warning')
            else:
                flash(f'Attendance marked successfully! {len(present_students)} present, {len(absent_students)} absent.', 'success')
            
            return render_template('report.html', 
                                 present=present_students, 
                                 absent=absent_students,
                                 report_file=report_filename,
                                 total_faces=len(face_locations),
                                 unknown_faces=unknown_faces_data,
                                 unknown_count=unknown_count,
                                 now=datetime.now())
        else:
            flash('Invalid file type. Please upload PNG, JPG, or JPEG files only.', 'danger')
            return redirect(request.url)
    
    return render_template('upload.html')

@app.route('/quick_add_student/<filename>', methods=['GET', 'POST'])
def quick_add_student(filename):
    """Quick add a student from an unknown face"""
    global recognizer
    
    if request.method == 'POST':
        student_name = request.form.get('student_name', '').strip()
        
        if not student_name:
            flash('Please enter a student name', 'danger')
            return redirect(url_for('quick_add_student', filename=filename))
        
        # Path to unknown face image
        unknown_face_path = os.path.join(app.config['UNKNOWN_FACES_FOLDER'], filename)
        
        if not os.path.exists(unknown_face_path):
            flash('Unknown face image not found', 'danger')
            return redirect(url_for('upload'))
        
        # Load current student encodings
        student_encodings = load_encodings()
        
        # Load the image and extract face encoding
        img = cv2.imread(unknown_face_path)
        
        if img is None:
            flash('Error loading image', 'danger')
            return redirect(url_for('quick_add_student', filename=filename))
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect face in the image
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) == 0:
            flash('No face detected in the image', 'danger')
            return redirect(url_for('quick_add_student', filename=filename))
        
        # Save the student data
        student_encodings[student_name] = {
            'id': len(student_encodings),
            'name': student_name,
            'email': '',  # Can be added later through admin panel
            'face_data': 'opencv_lbph'  # Placeholder for OpenCV LBPH
        }
        
        # Save student encodings to file
        save_encodings(student_encodings)
        
        # Copy the unknown face to known_students folder
        student_image_path = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], f"{student_name}.jpg")
        cv2.imwrite(student_image_path, img)
        
        # Retrain the recognizer with all students
        train_recognizer()
        
        # Load the trained recognizer
        if os.path.exists('encodings/face_recognizer.yml'):
            recognizer.read('encodings/face_recognizer.yml')
        
        # Copy the unknown face to known_students folder
        student_image_path = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], f"{student_name}.jpg")
        cv2.imwrite(student_image_path, img)
        
        # Delete the unknown face image
        os.remove(unknown_face_path)
        
        flash(f'Student "{student_name}" added successfully!', 'success')
        return redirect(url_for('upload'))
    
    # GET request - show the form
    return render_template('quick_add_student.html', filename=filename, now=datetime.now())

@app.route('/unknown_face/<filename>')
def unknown_face(filename):
    """Serve unknown face images"""
    return send_from_directory(app.config['UNKNOWN_FACES_FOLDER'], filename)

@app.route('/skip_unknown/<filename>', methods=['POST'])
def skip_unknown(filename):
    """Skip adding an unknown face"""
    unknown_face_path = os.path.join(app.config['UNKNOWN_FACES_FOLDER'], filename)
    
    if os.path.exists(unknown_face_path):
        os.remove(unknown_face_path)
        flash('Unknown face skipped', 'info')
    
    return redirect(url_for('upload'))

@app.route('/admin/add_student', methods=['GET', 'POST'])
def admin_add_student():
    """Add a new student to the system"""
    if request.method == 'POST':
        student_name = request.form.get('student_name', '').strip()
        
        if not student_name:
            flash('Please enter a student name', 'danger')
            return redirect(request.url)
        
        if 'file' not in request.files:
            flash('No file uploaded', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{student_name}.jpg")
            filepath = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], filename)
            file.save(filepath)
            
            encoding = encode_face(filepath, student_name)
            
            if encoding is not None:
                encodings = load_encodings()
                encodings[student_name] = encoding
                save_encodings(encodings)
                
                # Retrain recognizer with new student
                train_recognizer()
                
                flash(f'Student "{student_name}" added successfully!', 'success')
                return redirect(url_for('admin_add_student'))
            else:
                flash('No face detected in the image. Please upload a clear photo with a visible face.', 'danger')
                os.remove(filepath)
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload PNG, JPG, or JPEG files only.', 'danger')
            return redirect(request.url)
    
    encodings = load_encodings()
    students = list(encodings.keys())
    
    return render_template('admin_add_student.html', students=students)

@app.route('/admin/delete_student/<student_name>', methods=['POST'])
def delete_student(student_name):
    """Delete a student from the system"""
    encodings = load_encodings()
    
    if student_name in encodings:
        del encodings[student_name]
        save_encodings(encodings)
        
        image_path = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], f"{student_name}.jpg")
        if os.path.exists(image_path):
            os.remove(image_path)
        
        # Retrain recognizer
        train_recognizer()
        
        flash(f'Student "{student_name}" deleted successfully!', 'success')
    else:
        flash(f'Student "{student_name}" not found.', 'danger')
    
    return redirect(url_for('admin_add_student'))

@app.route('/download_report/<filename>')
def download_report(filename):
    """Download attendance report"""
    filepath = os.path.join(app.config['REPORTS_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    else:
        flash('Report file not found.', 'danger')
        return redirect(url_for('index'))

@app.route('/students')
def list_students():
    """List all registered students"""
    encodings = load_encodings()
    students = list(encodings.keys())
    return render_template('students.html', students=students)

if __name__ == '__main__':
    if not os.path.exists(app.config['ENCODINGS_FILE']):
        save_encodings({})
    
    # Run on all network interfaces for mobile/PC access
    # Use port 5200, accessible from any device on the network
    print("\n" + "="*60)
    print("🌐 Face Recognition Attendance System - Web Application")
    print("="*60)
    print("\n📱 Access from this PC:")
    print("   http://localhost:5200")
    print("   http://127.0.0.1:5200")
    print("\n📱 Access from Mobile/Other PC on same network:")
    print("   http://10.50.6.147:5200")
    print("   (Use your actual IP address)")
    print("\n💡 To find your IP: ipconfig (Windows) or ifconfig (Linux/Mac)")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5200, debug=True, threaded=True)
