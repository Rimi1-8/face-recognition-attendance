import os
import json
import face_recognition
import cv2
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['KNOWN_STUDENTS_FOLDER'] = 'known_students'
app.config['ENCODINGS_FILE'] = 'encodings/student_encodings_almost_4.json'
app.config['REPORTS_FOLDER'] = 'reports'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Ensure required directories exist
for folder in [app.config['UPLOAD_FOLDER'], app.config['KNOWN_STUDENTS_FOLDER'], 
               'encodings', app.config['REPORTS_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

def allowed_file(filename):
    """Check if file has an allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_encodings():
    """Load face encodings from JSON file"""
    if os.path.exists(app.config['ENCODINGS_FILE']):
        with open(app.config['ENCODINGS_FILE'], 'r') as f:
            data = json.load(f)
            # Convert lists back to numpy arrays
            encodings = {name: np.array(encoding) for name, encoding in data.items()}
            return encodings
    return {}

def save_encodings(encodings):
    """Save face encodings to JSON file"""
    # Convert numpy arrays to lists for JSON serialization
    data = {name: encoding.tolist() for name, encoding in encodings.items()}
    with open(app.config['ENCODINGS_FILE'], 'w') as f:
        json.dump(data, f, indent=2)

def encode_face(image_path):
    """Generate face encoding from an image file"""
    try:
        image = face_recognition.load_image_file(image_path)
        face_encodings = face_recognition.face_encodings(image)
        
        if len(face_encodings) > 0:
            return face_encodings[0]
        else:
            return None
    except Exception as e:
        print(f"Error encoding face: {e}")
        return None

def recognize_faces(image_path, known_encodings):
    """Recognize faces in an uploaded image"""
    try:
        image = face_recognition.load_image_file(image_path)
        face_locations = face_recognition.face_locations(image)
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        recognized_names = []
        
        for face_encoding in face_encodings:
            matches = []
            for name, known_encoding in known_encodings.items():
                # Compare faces using face_recognition library
                match = face_recognition.compare_faces([known_encoding], face_encoding, tolerance=0.6)
                if match[0]:
                    # Calculate face distance for better accuracy
                    face_distance = face_recognition.face_distance([known_encoding], face_encoding)
                    matches.append((name, face_distance[0]))
            
            if matches:
                # Get the best match (lowest distance)
                best_match = min(matches, key=lambda x: x[1])
                recognized_names.append(best_match[0])
            else:
                recognized_names.append("Unknown")
        
        return recognized_names, face_locations
    except Exception as e:
        print(f"Error recognizing faces: {e}")
        return [], []

def generate_attendance_report(present_students, absent_students):
    """Generate Excel attendance report"""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"attendance_{timestamp}.xlsx"
    filepath = os.path.join(app.config['REPORTS_FOLDER'], filename)
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Report"
    
    # Add header
    ws['A1'] = "Face Recognition Attendance Report"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:C1')
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws['A2'] = f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws.merge_cells('A2:C2')
    ws['A2'].alignment = Alignment(horizontal='center')
    
    # Add present students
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
    
    # Add absent students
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
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 10
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 15
    
    # Save workbook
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
            
            # Load known encodings
            known_encodings = load_encodings()
            
            if not known_encodings:
                flash('No students registered yet. Please add students first.', 'warning')
                return redirect(url_for('admin_add_student'))
            
            # Recognize faces
            recognized_names, face_locations = recognize_faces(filepath, known_encodings)
            
            # Remove duplicates
            recognized_names = list(set([name for name in recognized_names if name != "Unknown"]))
            
            # Determine present and absent students
            all_students = list(known_encodings.keys())
            present_students = recognized_names
            absent_students = [student for student in all_students if student not in present_students]
            
            # Generate report
            report_filename = generate_attendance_report(present_students, absent_students)
            
            flash(f'Attendance marked successfully! {len(present_students)} present, {len(absent_students)} absent.', 'success')
            return render_template('report.html', 
                                 present=present_students, 
                                 absent=absent_students,
                                 report_file=report_filename,
                                 total_faces=len(face_locations),
                                 now=datetime.now())
        else:
            flash('Invalid file type. Please upload PNG, JPG, or JPEG files only.', 'danger')
            return redirect(request.url)
    
    return render_template('upload.html')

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
            
            # Generate encoding
            encoding = encode_face(filepath)
            
            if encoding is not None:
                # Load existing encodings
                encodings = load_encodings()
                
                # Add new encoding
                encodings[student_name] = encoding
                
                # Save encodings
                save_encodings(encodings)
                
                flash(f'Student "{student_name}" added successfully!', 'success')
                return redirect(url_for('admin_add_student'))
            else:
                flash('No face detected in the image. Please upload a clear photo with a visible face.', 'danger')
                os.remove(filepath)  # Remove the saved file
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload PNG, JPG, or JPEG files only.', 'danger')
            return redirect(request.url)
    
    # Load current students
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
        
        # Try to delete the student's image file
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
    # Initialize encodings file if it doesn't exist
    if not os.path.exists(app.config['ENCODINGS_FILE']):
        save_encodings({})
    
    app.run(host='0.0.0.0', port=5200, debug=True)
