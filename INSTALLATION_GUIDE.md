# 🚀 Face Recognition Attendance System - Installation Guide

## ⚠️ Important Note for Windows Users

Installing `dlib` and `face-recognition` on Windows can be challenging due to compilation requirements. This guide provides multiple installation methods.

## 📋 Prerequisites

- **Python 3.10 or 3.11** (Python 3.12 may have compatibility issues with dlib)
- **Visual Studio Build Tools** (for C++ compilation)
- **CMake** (for dlib compilation)

## 🛠️ Method 1: Using Pre-built Wheels (Recommended for Windows)

### Step 1: Install Visual Studio Build Tools

1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "Desktop development with C++"
3. Restart your computer

### Step 2: Create Virtual Environment

```powershell
cd c:\Users\User\Documents\FaceRecognitionAttendance
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**If you get an execution policy error**, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Packages

```powershell
# Upgrade pip
python -m pip install --upgrade pip setuptools wheel

# Install CMAKE first
python -m pip install cmake

# Install dlib (this may take 10-15 minutes)
python -m pip install dlib

# Install remaining packages
python -m pip install Flask face-recognition opencv-python numpy pandas openpyxl Pillow
```

## 🛠️ Method 2: Using Conda (Easier Alternative)

If you have Anaconda or Miniconda installed:

```powershell
# Create conda environment
conda create -n face-attendance python=3.10
conda activate face-attendance

# Install packages
conda install -c conda-forge dlib
pip install Flask face-recognition opencv-python numpy pandas openpyxl Pillow
```

## 🛠️ Method 3: Without dlib (Simplified Version)

If you continue to have issues with dlib, you can use a simplified version with OpenCV's face detection:

### Install simplified requirements:
```powershell
pip install Flask opencv-python numpy pandas openpyxl Pillow
```

### Use the simplified app (see `app_opencv_only.py`)

## 🏃 Running the Application

Once all packages are installed:

```powershell
# Make sure you're in the project directory
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Activate virtual environment (if not already activated)
.\venv\Scripts\Activate.ps1

# Run the application
python app.py
```

The application will start on: **http://127.0.0.1:5200**

## 📦 Package Versions (Known to Work)

```
Flask==3.0.0
face-recognition==1.3.0
opencv-python==4.8.1.78
numpy==1.24.3
pandas==2.1.3
openpyxl==3.1.2
Pillow==10.1.0
dlib==19.24.2
cmake==3.27.9
```

## 🐛 Troubleshooting

### Problem: "CMake is not installed"
**Solution**: 
```powershell
python -m pip install cmake
# Add venv Scripts to PATH temporarily
$env:PATH = "$PWD\venv\Scripts;$env:PATH"
python -m pip install dlib
```

### Problem: "Microsoft Visual C++ 14.0 or greater is required"
**Solution**: Install Visual Studio Build Tools (see Step 1 above)

### Problem: "Scripts cannot be loaded" (PowerShell)
**Solution**: 
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: dlib installation takes too long or fails
**Solution**: 
1. Try using Conda (Method 2)
2. Use pre-compiled wheel from unofficial source
3. Use simplified OpenCV-only version (Method 3)

## ✅ Verifying Installation

Test if all packages are installed correctly:

```powershell
python -c "import flask; import cv2; import numpy; import pandas; import openpyxl; print('Basic packages OK')"
python -c "import face_recognition; print('Face recognition OK')"
```

## 🎯 Quick Start After Installation

1. **Add Students**: Navigate to http://127.0.0.1:5200/admin/add_student
2. **Upload Images**: Add student photos (clear, front-facing)
3. **Mark Attendance**: Go to http://127.0.0.1:5200/upload
4. **Upload Class Photo**: System will recognize faces and generate report
5. **Download Report**: Excel file with attendance will be generated

## 📞 Need Help?

If you continue to face issues:
1. Check Python version: `python --version` (should be 3.10 or 3.11)
2. Check if running as Administrator helps
3. Try the Conda method (Method 2)
4. Consider using Docker (see Dockerfile)

## 🐳 Docker Alternative (No Installation Headaches!)

```powershell
# Build Docker image
docker build -t face-attendance .

# Run container
docker run -p 5200:5200 face-attendance
```

Visit: http://localhost:5200

---

**Note**: The dlib compilation on Windows can take 10-20 minutes. Be patient and don't interrupt the process!
