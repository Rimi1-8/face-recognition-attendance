# 🧠 Face Recognition Attendance System

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

An intelligent **Face Recognition Attendance System** built with **Python**, **Flask**, and **Dlib's CNN-based face recognition** technology. This system automates attendance tracking by detecting and recognizing faces from uploaded images, generating comprehensive Excel reports.

## 📋 Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Docker Deployment](#docker-deployment)
- [Contributing](#contributing)

## ✨ Features

- **AI-Powered Face Recognition** - Uses Dlib's deep learning model with 99.38% accuracy
- **Automatic Attendance Marking** - Upload a class photo and get instant attendance results
- **Student Management** - Easy-to-use interface for adding and managing students
- **Excel Report Generation** - Comprehensive attendance reports with formatting
- **Real-time Face Detection** - Detects multiple faces in a single image
- **Responsive Web Interface** - Built with Bootstrap for mobile and desktop
- **Docker Support** - Easy deployment with containerization
- **Secure File Handling** - Validates file types and sizes

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|----------|
| **Backend** | Python 3.10+ | Core programming language |
| **Web Framework** | Flask 3.0.0 | Web application framework |
| **Face Recognition** | face_recognition (Dlib) | AI-based face detection & encoding |
| **Image Processing** | OpenCV | Image manipulation and processing |
| **Data Processing** | NumPy, Pandas | Data handling and analysis |
| **Report Generation** | OpenPyXL | Excel file creation |
| **Frontend** | HTML5, CSS3, Bootstrap 5 | User interface |
| **Production Server** | Gunicorn | WSGI HTTP server |
| **Containerization** | Docker | Application deployment |

## 📂 Project Structure

```
FaceRecognitionAttendance/
│
├── app.py                      # Main Flask application
├── wsgi.py                     # WSGI entry point for production
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── .dockerignore              # Docker ignore rules
│
├── templates/                  # HTML templates
│   ├── index.html             # Home page
│   ├── upload.html            # Upload attendance photo
│   ├── admin_add_student.html # Add/manage students
│   └── report.html            # Attendance report view
│
├── static/                     # Static assets
│   └── css/
│       └── style.css          # Custom styles
│
├── uploads/                    # Uploaded attendance photos
├── known_students/            # Student reference photos
├── encodings/                 # Face encodings JSON
│   └── student_encodings_almost_4.json
└── reports/                   # Generated Excel reports
```

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Visual Studio Build Tools (for Windows)
- CMake (for dlib compilation)

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd FaceRecognitionAttendance
```

### Step 2: Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Installing `dlib` may take some time as it requires compilation. Ensure you have CMake and C++ build tools installed.

### Step 4: Run the Application

```bash
python app.py
```

The application will be available at: **http://127.0.0.1:5200**

## 💻 Usage

### Adding Students

1. Navigate to **Manage Students** page
2. Enter student name
3. Upload a clear, front-facing photo
4. Click **Add Student**

**Photo Guidelines:**
- Clear, front-facing photo
- Good lighting
- No glasses or face coverings
- Only one face in the photo
- Supported formats: JPG, JPEG, PNG

### Marking Attendance

1. Navigate to **Mark Attendance** page
2. Upload a class photo containing students
3. Click **Mark Attendance**
4. View the attendance report
5. Download Excel report

## 🧠 How It Works

### 1. Face Encoding

When a student is added:
- The system loads the uploaded image
- Detects the face using Dlib's CNN detector
- Generates a 128-dimensional face encoding (numerical representation)
- Stores the encoding in `encodings/student_encodings_almost_4.json`

### 2. Face Recognition

When attendance is marked:
- Load the class photo
- Detect all faces in the image
- Generate encodings for each detected face
- Compare with stored encodings using Euclidean distance
- If distance ≤ 0.6 → **Match found (Present)**
- If distance > 0.6 → **No match (Absent or Unknown)**

### 3. Report Generation

- Create an Excel workbook using OpenPyXL
- Add present students (green highlighting)
- Add absent students (red highlighting)
- Include attendance statistics
- Save with timestamp

## 🐳 Docker Deployment

### Build Docker Image

```bash
docker build -t face-attendance-system .
```

### Run Container

```bash
docker run -p 5200:5200 face-attendance-system
```

### Docker Compose (Optional)

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "5200:5200"
    volumes:
      - ./uploads:/app/uploads
      - ./reports:/app/reports
      - ./encodings:/app/encodings
      - ./known_students:/app/known_students
```

Run with:
```bash
docker-compose up -d
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [face_recognition](https://github.com/ageitgey/face_recognition) by Adam Geitgey
- [Dlib](http://dlib.net/) by Davis King
- [Flask](https://flask.palletsprojects.com/) by Pallets
- [Bootstrap](https://getbootstrap.com/) for UI components

## 📞 Support

For issues, questions, or suggestions:
- Open an Issue on GitHub
- Email: your.email@example.com

---

**Made with ❤️ using Python and Flask**
