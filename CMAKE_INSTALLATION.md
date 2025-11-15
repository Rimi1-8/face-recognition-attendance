# 🔧 Installing CMAKE for Face Recognition Project

## Why CMAKE is Needed

The `dlib` library (used by `face-recognition`) requires C++ compilation on Windows. CMAKE is the build system that compiles dlib from source code.

## 📥 Step-by-Step CMAKE Installation

### Option 1: Install CMAKE from cmake.org (Recommended)

#### Step 1: Download CMAKE
1. Visit: https://cmake.org/download/
2. Download: **Windows x64 Installer** (latest version)
   - File name: `cmake-X.XX.X-windows-x86_64.msi`

#### Step 2: Install CMAKE
1. Run the downloaded `.msi` file
2. **IMPORTANT**: During installation, select:
   - ✅ **"Add CMake to the system PATH for all users"**
   OR
   - ✅ **"Add CMake to the system PATH for the current user"**

![CMAKE Installation](https://cmake.org/wp-content/uploads/2018/11/cmake_install_path.png)

3. Click "Next" and complete installation
4. **Restart your computer** (or at least restart PowerShell)

#### Step 3: Verify Installation
Open a **new PowerShell window** and run:
```powershell
cmake --version
```

You should see:
```
cmake version 3.XX.X
CMake suite maintained and supported by Kitware (kitware.com/cmake).
```

### Option 2: Install CMAKE via Chocolatey (Windows Package Manager)

If you have Chocolatey installed:

```powershell
# Run PowerShell as Administrator
choco install cmake --installargs 'ADD_CMAKE_TO_PATH=System'

# Verify
cmake --version
```

### Option 3: Install CMAKE via winget (Windows 11)

```powershell
# Run PowerShell as Administrator
winget install --id Kitware.CMake

# Verify
cmake --version
```

## 🔨 After CMAKE Installation: Install dlib

Once CMAKE is properly installed and verified:

```powershell
# Navigate to project
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dlib (this will take 10-20 minutes)
python -m pip install dlib

# Install remaining packages
python -m pip install Flask face-recognition opencv-python numpy pandas openpyxl Pillow

# Run the full version
python app.py
```

## 🐛 Troubleshooting

### Problem: "cmake --version" not recognized after installation

**Solution**:
1. **Restart PowerShell** (close and reopen)
2. If still not working, **restart your computer**
3. If still not working, manually add to PATH:
   - Search for "Environment Variables" in Windows
   - Edit "Path" variable
   - Add: `C:\Program Files\CMake\bin`
   - Click OK and restart PowerShell

### Problem: "execution policy" error when activating venv

**Solution**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: dlib installation still fails

**Possible causes**:
1. **Missing Visual Studio Build Tools**
   - Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Install "Desktop development with C++"
   
2. **Python version incompatibility**
   - dlib works best with Python 3.10 or 3.11
   - Python 3.12 may have issues
   
3. **32-bit Python**
   - Make sure you're using 64-bit Python
   - Check with: `python -c "import struct; print(struct.calcsize('P') * 8)"`
   - Should output: `64`

## ✅ Verification Checklist

Before attempting to install dlib, verify:

- [ ] CMAKE installed: `cmake --version` ✓
- [ ] Python 64-bit: `python -c "import struct; print(struct.calcsize('P') * 8)"` outputs 64
- [ ] Python version 3.10 or 3.11: `python --version`
- [ ] Visual Studio Build Tools installed (for C++ compilation)
- [ ] Virtual environment activated (prompt shows `(venv)`)

## 🚀 Quick Alternative: Use the Simplified Version

If CMAKE installation continues to be problematic, use the simplified OpenCV-only version:

```powershell
.\venv\Scripts\python.exe app_opencv_only.py
```

This version works without dlib and is already running on your system!

## 📞 Need More Help?

If you're still having issues:
1. Use the **simplified OpenCV version** (no dlib needed) ✅
2. Use **Docker** (no Windows setup needed) ✅
3. Use **Anaconda/Miniconda** (easier package management)
4. Consider cloud deployment (no local installation needed)

---

**Remember**: The simplified version (`app_opencv_only.py`) is already working on your system and provides face detection and recognition capabilities without the complexity of dlib installation!
