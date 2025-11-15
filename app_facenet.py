"""
Face Recognition Attendance System with FaceNet-PyTorch
NOVELTY: Uses MTCNN for face detection and InceptionResnetV1 for embeddings
Higher accuracy than dlib (99.63% on LFW dataset)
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
from PIL import Image
import torch
from facenet_pytorch import MTCNN, InceptionResnetV1

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['KNOWN_STUDENTS_FOLDER'] = 'known_students'
app.config['ENCODINGS_FILE'] = 'encodings/student_encodings_facenet.pkl'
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

# Initialize FaceNet models
print("🔧 Initializing FaceNet-PyTorch models...")
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"   Using device: {device}")

# MTCNN for face detection
mtcnn = MTCNN(
    image_size=160, 
    margin=0, 
    min_face_size=20,
    thresholds=[0.6, 0.7, 0.7],
    factor=0.709, 
    post_process=True,
    device=device
)

# InceptionResnetV1 for face recognition (pretrained on VGGFace2)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)
print("✅ FaceNet models loaded successfully!\n")

def allowed_file(filename):
    """Check if file has an allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_encodings():
    """Load face encodings from pickle file"""
    if os.path.exists(app.config['ENCODINGS_FILE']):
        import pickle
        with open(app.config['ENCODINGS_FILE'], 'rb') as f:
            return pickle.load(f)
    return {}

def save_encodings(encodings):
    """Save face encodings to pickle file"""
    import pickle
    with open(app.config['ENCODINGS_FILE'], 'wb') as f:
        pickle.dump(encodings, f)

def encode_face(image_path):
    """Generate face encoding using FaceNet"""
    try:
        # Load image
        img = Image.open(image_path).convert('RGB')
        
        # Detect face using MTCNN
        img_cropped = mtcnn(img)
        
        if img_cropped is not None:
            # Generate embedding using InceptionResnetV1
            img_cropped = img_cropped.unsqueeze(0).to(device)
            with torch.no_grad():
                embedding = resnet(img_cropped).cpu().numpy()[0]
            
            return embedding
        else:
            return None
    except Exception as e:
        print(f"Error encoding face: {e}")
        return None

def recognize_faces(image_path, known_encodings, threshold=0.6):
    """Recognize faces in uploaded image using FaceNet"""
    try:
        # Load image
        img = Image.open(image_path).convert('RGB')
        
        # Detect all faces using MTCNN
        boxes, probs = mtcnn.detect(img)
        
        if boxes is None:
            return [], [], []
        
        recognized_names = []
        unknown_faces_data = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Convert PIL image to OpenCV format for saving crops
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        
        # Process each detected face
        for idx, box in enumerate(boxes):
            # Crop face
            face = img.crop(box)
            face = face.resize((160, 160))
            
            # Convert to tensor
            face_tensor = torch.tensor(np.array(face)).permute(2, 0, 1).float()
            face_tensor = (face_tensor - 127.5) / 128.0
            face_tensor = face_tensor.unsqueeze(0).to(device)
            
            # Generate embedding
            with torch.no_grad():
                embedding = resnet(face_tensor).cpu().numpy()[0]
            
            # Compare with known faces
            min_distance = float('inf')
            recognized_name = "Unknown"
            
            for name, known_embedding in known_encodings.items():
                # Calculate Euclidean distance
                distance = np.linalg.norm(embedding - known_embedding)
                
                if distance < min_distance and distance < threshold:
                    min_distance = distance
                    recognized_name = name
            
            recognized_names.append(recognized_name)
            
            # If unknown face, save the cropped face image
            if recognized_name == "Unknown":
                x1, y1, x2, y2 = map(int, box)
                face_crop = img_cv[y1:y2, x1:x2]
                unknown_filename = f"unknown_{timestamp}_{idx}.jpg"
                unknown_path = os.path.join(app.config['UNKNOWN_FACES_FOLDER'], unknown_filename)
                cv2.imwrite(unknown_path, face_crop)
                unknown_faces_data.append({'filename': unknown_filename, 'index': idx})
                print(f"💾 Saved unknown face: {unknown_filename}")
        
        return recognized_names, boxes, unknown_faces_data
        
    except Exception as e:
        print(f"Error recognizing faces: {e}")
        return [], [], []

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
            student_email = student_data.get('email', '').strip() if isinstance(student_data, dict) else ''
            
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

def generate_attendance_report(present_students, absent_students):
    """Generate Excel attendance report"""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"attendance_{timestamp}.xlsx"
    filepath = os.path.join(app.config['REPORTS_FOLDER'], filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Report"
    
    ws['A1'] = "Face Recognition Attendance Report (FaceNet-PyTorch)"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:C1')
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws['A2'] = f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws['A2'].font = Font(size=10, italic=True)
    ws.merge_cells('A2:C2')
    ws['A2'].alignment = Alignment(horizontal='center')
    
    ws['A3'] = "Model: MTCNN + InceptionResnetV1 (VGGFace2)"
    ws['A3'].font = Font(size=9, italic=True, color="666666")
    ws.merge_cells('A3:C3')
    ws['A3'].alignment = Alignment(horizontal='center')
    
    ws['A5'] = "Present Students"
    ws['A5'].font = Font(bold=True, size=12)
    ws['A5'].fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
    
    row = 6
    ws['A6'] = "Sr. No."
    ws['B6'] = "Student Name"
    ws['C6'] = "Status"
    
    for col in ['A6', 'B6', 'C6']:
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
                flash(f'Attendance marked using FaceNet! {len(present_students)} present, {len(absent_students)} absent. {unknown_count} unknown face(s) detected!', 'warning')
            else:
                flash(f'Attendance marked successfully using FaceNet! {len(present_students)} present, {len(absent_students)} absent.', 'success')
            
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
        
        # Load known encodings
        known_encodings = load_encodings()
        
        # Load the image and extract face encoding
        img = Image.open(unknown_face_path).convert('RGB')
        
        # Detect face using MTCNN
        boxes, _ = mtcnn.detect(img)
        
        if boxes is None or len(boxes) == 0:
            flash('No face detected in the image', 'danger')
            return redirect(url_for('quick_add_student', filename=filename))
        
        # Crop and process the face
        box = boxes[0]  # Use the first detected face
        face = img.crop(box)
        face = face.resize((160, 160))
        face_tensor = torch.tensor(np.array(face)).permute(2, 0, 1).float()
        face_tensor = (face_tensor - 127.5) / 128.0
        face_tensor = face_tensor.unsqueeze(0).to(device)
        
        # Generate embedding
        with torch.no_grad():
            embedding = resnet(face_tensor).cpu().numpy()[0]
        
        # Save the student encoding
        known_encodings[student_name] = embedding.tolist()
        save_encodings(known_encodings)
        
        # Copy the unknown face to known_students folder
        student_image_path = os.path.join(app.config['KNOWN_STUDENTS_FOLDER'], f"{student_name}.jpg")
        img.save(student_image_path)
        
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
            
            encoding = encode_face(filepath)
            
            if encoding is not None:
                encodings = load_encodings()
                encodings[student_name] = encoding
                save_encodings(encodings)
                
                flash(f'Student "{student_name}" added successfully with FaceNet encoding!', 'success')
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
    print("\n" + "="*60)
    print("🌐 Face Recognition Attendance System - FaceNet Edition")
    print("="*60)
    print("\n🧠 Model: MTCNN + InceptionResnetV1 (VGGFace2)")
    print("📊 Accuracy: 99.63% on LFW dataset")
    print("\n📱 Access from this PC:")
    print("   http://localhost:5200")
    print("   http://127.0.0.1:5200")
    print("\n📱 Access from Mobile/Other PC on same network:")
    print("   http://10.50.6.147:5200")
    print("   (Use your actual IP address)")
    print("\n💡 To find your IP: ipconfig (Windows) or ifconfig (Linux/Mac)")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5200, debug=True, threaded=True)
