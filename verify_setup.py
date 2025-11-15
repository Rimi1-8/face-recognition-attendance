"""
Setup Verification Script for Face Recognition Attendance System
Run this script to verify all dependencies and configurations are correct
"""
import sys
import os

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro} (Compatible)")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor}.{version.micro} (Need 3.8+)")
        return False

def check_imports():
    """Check if all required packages can be imported"""
    print("\n✓ Checking required packages...")
    packages = {
        'flask': 'Flask',
        'cv2': 'opencv-contrib-python',
        'numpy': 'numpy',
        'pandas': 'pandas',
        'openpyxl': 'openpyxl',
        'PIL': 'Pillow',
        'werkzeug': 'Werkzeug'
    }
    
    all_ok = True
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - Run: pip install {package}")
            all_ok = False
    
    return all_ok

def check_opencv_contrib():
    """Check if OpenCV contrib modules are available"""
    print("\n✓ Checking OpenCV LBPH Face Recognizer...")
    try:
        import cv2
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        print("  ✅ OpenCV LBPH Face Recognizer available")
        return True
    except AttributeError:
        print("  ❌ OpenCV LBPH not available - Install opencv-contrib-python")
        print("     Run: pip uninstall opencv-python")
        print("     Then: pip install opencv-contrib-python==4.8.1.78")
        return False
    except Exception as e:
        print(f"  ⚠️  Error checking OpenCV: {str(e)[:100]}")
        print("     Try reinstalling: pip install --upgrade opencv-contrib-python==4.8.1.78 numpy==1.24.3")
        return False

def check_directories():
    """Check if all required directories exist"""
    print("\n✓ Checking required directories...")
    directories = ['uploads', 'known_students', 'encodings', 'reports', 'unknown_faces', 'templates', 'static']
    
    all_ok = True
    for directory in directories:
        if os.path.exists(directory):
            print(f"  ✅ {directory}/")
        else:
            print(f"  ⚠️  {directory}/ (will be created on startup)")
    
    return all_ok

def check_templates():
    """Check if all required templates exist"""
    print("\n✓ Checking template files...")
    templates = [
        'index.html',
        'upload.html',
        'report.html',
        'quick_add_student.html',
        'admin_add_student.html',
        'students.html'
    ]
    
    all_ok = True
    for template in templates:
        path = os.path.join('templates', template)
        if os.path.exists(path):
            print(f"  ✅ {template}")
        else:
            print(f"  ❌ {template} - Missing!")
            all_ok = False
    
    return all_ok

def check_main_apps():
    """Check if main application files exist"""
    print("\n✓ Checking application files...")
    apps = [
        ('app_opencv_only.py', 'OpenCV LBPH version (Recommended for beginners)'),
        ('app_facenet.py', 'FaceNet version (Higher accuracy)'),
        ('app_complete.py', 'FaceNet with email (Full features)')
    ]
    
    all_ok = True
    for app_file, description in apps:
        if os.path.exists(app_file):
            print(f"  ✅ {app_file} - {description}")
        else:
            print(f"  ❌ {app_file} - Missing!")
            all_ok = False
    
    return all_ok

def check_flask_version():
    """Check Flask version compatibility"""
    print("\n✓ Checking Flask version...")
    try:
        import flask
        version = flask.__version__
        major, minor, patch = map(int, version.split('.'))
        
        if major >= 3:
            print(f"  ✅ Flask {version} (Compatible)")
            return True
        else:
            print(f"  ⚠️  Flask {version} (Upgrade recommended: pip install Flask==3.1.2)")
            return True
    except Exception as e:
        print(f"  ❌ Error checking Flask: {e}")
        return False

def print_summary(results):
    """Print final summary"""
    print("\n" + "="*70)
    print("SETUP VERIFICATION SUMMARY")
    print("="*70)
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check}")
    
    print("="*70)
    
    if all_passed:
        print("\n🎉 All checks passed! You're ready to run the application.")
        print("\nTo start the application:")
        print("  1. For beginners: python app_opencv_only.py")
        print("  2. For FaceNet: python app_facenet.py")
        print("  3. For full features: python app_complete.py")
        print("\nThen open: http://localhost:5200")
    else:
        print("\n⚠️  Some checks failed. Please install missing dependencies:")
        print("  pip install -r requirements_simple.txt")
    
    print()

def main():
    """Run all verification checks"""
    print("="*70)
    print("FACE RECOGNITION ATTENDANCE SYSTEM - SETUP VERIFICATION")
    print("="*70)
    
    results = {
        'Python Version': check_python_version(),
        'Required Packages': check_imports(),
        'OpenCV LBPH': check_opencv_contrib(),
        'Directories': check_directories(),
        'Templates': check_templates(),
        'Application Files': check_main_apps(),
        'Flask Version': check_flask_version()
    }
    
    print_summary(results)

if __name__ == '__main__':
    main()
