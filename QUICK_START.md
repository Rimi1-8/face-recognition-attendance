# Face Recognition Attendance System - Quick Start Guide

## 🚀 Quick Setup (5 Minutes)

### Step 1: Install Dependencies
```bash
# Install Python packages
pip install -r requirements_simple.txt
```

### Step 2: Verify Setup
```bash
# Run verification script
python verify_setup.py
```

### Step 3: Start the Application
```bash
# Start the web server
python app_opencv_only.py
```

### Step 4: Access the Application
Open your browser and navigate to:
- **http://localhost:5200**

---

## 📋 First Time Usage

### 1. Add Students
1. Click **"Manage Students"** in the navigation bar
2. Upload a clear photo of each student's face
3. Enter their name
4. Click **"Add Student"**

### 2. Mark Attendance
1. Click **"Mark Attendance"** in the navigation bar
2. Upload a group photo containing student faces
3. The system will:
   - Recognize known students (marked present)
   - Detect unknown faces (prompt to add or skip)
   - Send email to absent students (if email configured)
4. View the attendance report

### 3. Handle Unknown Faces
When unknown faces are detected:
- **Add as Student**: Click to quickly add them to the system
- **Skip**: Ignore the unknown face

---

## ⚙️ Email Configuration (Optional)

To enable show cause emails for absent students:

1. **Get Gmail App Password:**
   - Go to Google Account settings
   - Enable 2-factor authentication
   - Generate an "App Password" for email
   
2. **Set Environment Variables:**

**Windows PowerShell:**
```powershell
$env:MAIL_USERNAME = "your-email@gmail.com"
$env:MAIL_PASSWORD = "your-app-password"
```

**Windows CMD:**
```cmd
set MAIL_USERNAME=your-email@gmail.com
set MAIL_PASSWORD=your-app-password
```

**Linux/Mac:**
```bash
export MAIL_USERNAME="your-email@gmail.com"
export MAIL_PASSWORD="your-app-password"
```

3. **Add Student Emails:**
   - Edit student records in the admin panel
   - Add email addresses for each student

---

## 🎯 Three Application Versions

### 1. **app_opencv_only.py** (Recommended for Beginners)
- Uses OpenCV LBPH face recognition
- Lightweight and easy to install
- No GPU required
- Fast on any computer

### 2. **app_facenet.py** (Higher Accuracy)
- Uses FaceNet deep learning model
- 99.63% accuracy on LFW dataset
- Requires PyTorch installation
- Better for production use

### 3. **app_complete.py** (Full Features)
- FaceNet with email integration
- Admin notifications
- Show cause emails to absent students
- Best for complete deployment

To switch versions, simply run the desired app:
```bash
python app_opencv_only.py    # Lightweight
python app_facenet.py         # Accurate
python app_complete.py        # Complete
```

---

## 📱 Mobile Access

To access from mobile devices on the same network:

1. Find your computer's IP address:

**Windows:**
```powershell
ipconfig
```
Look for "IPv4 Address"

**Linux/Mac:**
```bash
ifconfig
```

2. On your mobile device, open browser and visit:
```
http://YOUR-IP-ADDRESS:5200
```

Example: `http://192.168.1.100:5200`

---

## 🗂️ File Structure

```
FaceRecognitionAttendance/
├── app_opencv_only.py       # Main application (OpenCV)
├── app_facenet.py            # FaceNet version
├── app_complete.py           # Complete with emails
├── verify_setup.py           # Setup verification
├── requirements_simple.txt   # Dependencies
├── templates/                # HTML templates
│   ├── index.html
│   ├── upload.html
│   ├── report.html
│   ├── quick_add_student.html
│   └── admin_add_student.html
├── static/css/               # Stylesheets
├── known_students/           # Student face images
├── encodings/                # Face encodings
├── reports/                  # Excel attendance reports
├── unknown_faces/            # Unknown face crops
└── uploads/                  # Temporary uploads
```

---

## 🐛 Troubleshooting

### "OpenCV LBPH not available"
```bash
pip uninstall opencv-python
pip install opencv-contrib-python==4.8.1.78
```

### "No module named 'cv2'"
```bash
pip install opencv-contrib-python==4.8.1.78
```

### "Port 5200 already in use"
Edit the app file and change the port:
```python
app.run(host='0.0.0.0', port=5300, debug=True)  # Use 5300 instead
```

### "No face detected"
- Ensure photo is well-lit
- Face should be clearly visible
- Use front-facing photos
- Minimum face size: 50x50 pixels

### Email not sending
- Check Gmail app password is correct
- Verify environment variables are set
- Check internet connection
- Ensure student has valid email address

---

## 📊 Reports

Attendance reports are automatically generated as Excel files:
- Location: `reports/` folder
- Format: `attendance_YYYY-MM-DD_HH-MM-SS.xlsx`
- Contains: Present students, absent students, statistics
- Download: Click "Download Excel Report" on report page

---

## 🔒 Security Notes

1. **Secret Key**: Change the default secret key in production:
   ```python
   app.secret_key = 'your-unique-secret-key-here'
   ```

2. **Email Credentials**: Never commit credentials to version control
   - Use environment variables
   - Add `.env` file to `.gitignore`

3. **Network Access**: When running on `0.0.0.0`, ensure your network is secure

---

## 💡 Tips for Best Results

### Photography Guidelines:
- ✅ Good lighting (natural or bright indoor)
- ✅ Face clearly visible
- ✅ Minimal shadows
- ✅ Front-facing or slight angle
- ✅ Single person per enrollment photo
- ✅ Multiple people OK for attendance photos

### System Usage:
- Add at least 3-5 students for testing
- Use high-quality images (JPG, PNG)
- Keep student names unique
- Regular backups of `encodings/` folder

---

## 🎓 Advanced Features

### Unknown Face Detection
- Automatically detects faces not in the database
- Saves cropped face images for review
- Quick-add interface for immediate enrollment

### Show Cause Emails
- Automatically sent to absent students
- Professional HTML email template
- Includes date, time, and policy notice
- Runs in background thread (non-blocking)

### Multi-platform Support
- Windows, Linux, macOS
- Desktop and mobile browsers
- Network-accessible from any device

---

## 📞 Support

For issues or questions:
1. Run `python verify_setup.py` to check setup
2. Check console output for error messages
3. Review this quick start guide
4. Check `DOCUMENTATION_INDEX.md` for detailed docs

---

## 🎉 You're Ready!

Start the application and begin marking attendance:
```bash
python app_opencv_only.py
```

Then visit: **http://localhost:5200**

Happy attendance tracking! 📸✅
