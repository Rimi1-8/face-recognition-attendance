# Troubleshooting Guide - Face Recognition Attendance System

## 🔧 Common Installation Issues

### Issue 1: ImportError for numpy or OpenCV

**Error Message:**
```
ImportError: cannot import name 'NDArray' from 'numpy._typing'
ModuleNotFoundError: No module named 'cv2'
```

**Solution:**
```bash
# Uninstall conflicting packages
pip uninstall opencv-python opencv-contrib-python numpy pandas -y

# Reinstall with compatible versions
pip install numpy==1.24.3
pip install opencv-contrib-python==4.8.1.78
pip install pandas==2.0.3
pip install Flask==3.1.2 Werkzeug==3.0.1 openpyxl==3.1.2 Pillow==10.1.0
```

---

### Issue 2: OpenCV LBPH Face Recognizer not available

**Error Message:**
```
AttributeError: module 'cv2' has no attribute 'face'
```

**Solution:**
You have `opencv-python` instead of `opencv-contrib-python`. The contrib version includes the face recognition module.

```bash
pip uninstall opencv-python -y
pip install opencv-contrib-python==4.8.1.78
```

---

### Issue 3: Port 5200 already in use

**Error Message:**
```
OSError: [WinError 10048] Only one usage of each socket address is normally permitted
```

**Solution 1 - Change Port:**
Edit the application file (app_opencv_only.py):
```python
# Change this line at the end of the file:
app.run(host='0.0.0.0', port=5300, debug=True)  # Use different port
```

**Solution 2 - Kill Process:**
```powershell
# Windows PowerShell
Get-Process -Id (Get-NetTCPConnection -LocalPort 5200).OwningProcess | Stop-Process -Force
```

---

### Issue 4: Email not sending

**Symptoms:**
- Show cause emails not received
- No email errors in console

**Solutions:**

1. **Check Gmail App Password:**
```powershell
# Windows PowerShell - Test environment variables
echo $env:MAIL_USERNAME
echo $env:MAIL_PASSWORD
```

If empty, set them:
```powershell
$env:MAIL_USERNAME = "your-email@gmail.com"
$env:MAIL_PASSWORD = "your-16-char-app-password"
```

2. **Generate Gmail App Password:**
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification
   - Go to "App passwords"
   - Generate password for "Mail"
   - Use this 16-character password (no spaces)

3. **Check Student Email:**
   - Students must have valid email addresses in the system
   - Edit student records to add emails

---

### Issue 5: "No face detected in the image"

**Causes:**
- Poor lighting
- Face too small
- Face at extreme angle
- Low image quality

**Solutions:**
- Use well-lit photos
- Face should be at least 100x100 pixels
- Use front-facing or slight angle photos
- Ensure face is clearly visible
- Avoid sunglasses or masks
- Try uploading a different photo

---

### Issue 6: Face not recognized (marked as Unknown)

**Causes:**
- Different lighting conditions
- Different facial expression
- Face angle changed significantly
- Model not trained properly

**Solutions:**

**For OpenCV version (app_opencv_only.py):**
```python
# Adjust confidence threshold in recognize_faces function
if confidence < 100:  # Try increasing to 120 if too strict
    name = label_map.get(str(label), "Unknown")
```

**For FaceNet version:**
```python
# Adjust threshold in recognize_faces function
def recognize_faces(image_path, known_encodings, threshold=0.6):
    # Try threshold=0.7 or 0.8 for more lenient matching
```

**General Fix:**
- Re-enroll the student with better quality photo
- Use consistent lighting when enrolling and marking attendance
- Ensure face is properly visible in enrollment photo

---

### Issue 7: Flask/Werkzeug Compatibility Errors

**Error Message:**
```
ImportError: cannot import name '_get_current_object' from 'werkzeug.local'
AttributeError: 'Flask' object has no attribute 'before_first_request'
```

**Solution:**
```bash
pip install Flask==3.1.2 Werkzeug==3.0.1
```

---

### Issue 8: Template not found

**Error Message:**
```
jinja2.exceptions.TemplateNotFound: index.html
```

**Solution:**
Ensure you're running the application from the correct directory:
```bash
cd c:\Users\User\Documents\FaceRecognitionAttendance
python app_opencv_only.py
```

Check templates folder exists:
```
FaceRecognitionAttendance/
├── templates/
│   ├── index.html
│   ├── upload.html
│   ├── report.html
│   ├── quick_add_student.html
│   └── admin_add_student.html
```

---

### Issue 9: Cannot access from mobile device

**Problem:**
Mobile device can't connect to http://YOUR-IP:5200

**Solutions:**

1. **Check Firewall:**
```powershell
# Windows - Allow Python through firewall
New-NetFirewallRule -DisplayName "Python Flask" -Direction Inbound -Program "C:\Python311\python.exe" -Action Allow
```

2. **Verify IP Address:**
```powershell
ipconfig
```
Look for IPv4 Address (e.g., 192.168.1.100)

3. **Ensure Same Network:**
- Computer and mobile device must be on same WiFi network
- Corporate/school networks may block inter-device communication

4. **Test Connection:**
```powershell
# From computer, check if server is listening
netstat -an | findstr "5200"
```

---

### Issue 10: Recognizer not updating after adding student

**Problem:**
Newly added students not being recognized

**Solution:**

The recognizer needs to be retrained. This should happen automatically, but if not:

1. **Delete old model files:**
```bash
rm encodings/face_recognizer.yml
rm encodings/label_map.json
```

2. **Restart application:**
```bash
python app_opencv_only.py
```

3. **Add student again** - This will trigger retraining

---

### Issue 11: Excel report not downloading

**Error:**
Report generates but download fails

**Solution:**

1. **Check reports folder exists:**
```bash
mkdir reports
```

2. **Check file permissions:**
Ensure the application has write permissions to the reports folder

3. **Browser issue:**
- Try a different browser
- Check browser download settings
- Look in browser's download folder

---

### Issue 12: Unknown faces not being saved

**Problem:**
Unknown faces detected but not showing in report

**Solution:**

1. **Check unknown_faces folder exists:**
```bash
mkdir unknown_faces
```

2. **Verify configuration:**
Check app configuration has:
```python
app.config['UNKNOWN_FACES_FOLDER'] = 'unknown_faces'
```

3. **Check disk space:**
Ensure sufficient disk space for saving images

---

## 🔍 Debugging Tips

### Enable Detailed Error Messages

In the application file, ensure debug mode is on:
```python
app.run(host='0.0.0.0', port=5200, debug=True)
```

### Check Console Output

Always run the application from terminal/command prompt to see error messages:
```bash
python app_opencv_only.py
```

Watch for:
- Import errors
- File permission errors
- Network binding errors
- Face detection warnings

### Verify Setup

Run the verification script:
```bash
python verify_setup.py
```

This checks:
- Python version
- Required packages
- Directory structure
- Template files
- Application files

---

## 📊 Performance Issues

### Slow Face Recognition

**For OpenCV version:**
- Already optimized for speed
- Processing time depends on image size and number of faces

**For FaceNet version:**
- Much slower than OpenCV version
- Consider using OpenCV version for faster processing
- Or use GPU acceleration with CUDA-enabled PyTorch

### High Memory Usage

**Solutions:**
- Reduce image resolution before processing
- Process fewer faces at once
- Use OpenCV version instead of FaceNet
- Restart application periodically

---

## 🆘 Still Having Issues?

### Information to Collect:

1. **Python Version:**
```bash
python --version
```

2. **Installed Packages:**
```bash
pip list | findstr "Flask opencv numpy pandas"
```

3. **Error Message:**
Copy the complete error traceback from console

4. **Operating System:**
- Windows 10/11
- Linux (which distribution)
- macOS (which version)

5. **What You Were Trying To Do:**
- Installing packages
- Running application
- Adding student
- Marking attendance
- etc.

### Quick Fixes to Try:

1. **Clean Install:**
```bash
# Remove all packages
pip uninstall opencv-python opencv-contrib-python numpy pandas Flask Werkzeug openpyxl Pillow -y

# Reinstall from requirements
pip install -r requirements_simple.txt
```

2. **Use Virtual Environment:**
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install packages
pip install -r requirements_simple.txt
```

3. **Try Different Application Version:**
If one version doesn't work, try another:
- `app_opencv_only.py` - Simplest, most compatible
- `app_facenet.py` - Requires PyTorch
- `app_complete.py` - Requires PyTorch + email setup

---

## ✅ Prevention

### Best Practices:

1. **Use Compatible Python Version:**
   - Python 3.8, 3.9, 3.10, or 3.11
   - Avoid Python 3.12 (some packages not yet compatible)

2. **Install Exact Package Versions:**
   - Use requirements file: `pip install -r requirements_simple.txt`
   - Don't mix opencv-python and opencv-contrib-python

3. **Run from Correct Directory:**
   - Always run from project root
   - Check pwd/cd before running

4. **Keep Backup of Encodings:**
   - Regularly backup `encodings/` folder
   - Contains all student face data

5. **Test After Installation:**
   - Run `python verify_setup.py`
   - Add test student before production use

---

## 📝 Summary Checklist

Before reporting an issue, verify:

- [ ] Python 3.8-3.11 installed
- [ ] Ran `pip install -r requirements_simple.txt`
- [ ] Ran `python verify_setup.py` successfully
- [ ] Running from correct directory
- [ ] Templates folder exists with HTML files
- [ ] opencv-contrib-python installed (not opencv-python)
- [ ] No conflicting package versions
- [ ] Console shows no error messages
- [ ] Tried restarting the application

If all checks pass and issue persists, it may be environment-specific.

---

**Last Updated:** November 2025  
**For:** Face Recognition Attendance System v3.0
