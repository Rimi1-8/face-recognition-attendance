
# 🧠 Face Recognition Attendance System — Project Documentation

## 📘 Overview

This project is a **Face Recognition Attendance System** built using **Python** and **Flask**, which automates attendance tracking using facial recognition technology.  
It detects faces from images, identifies students by comparing them to pre-stored encodings, and marks them as **Present** or **Absent** in an Excel report.

---

## 🧩 Architecture Overview

![Architecture Diagram](architecture_diagram_v2.png)

### **Step-by-Step Flow**
1. **User Uploads Image** → Through the Flask web interface (admin or teacher).
2. **Flask App Handles Request** → Saves the uploaded image to `uploads/`.
3. **Face Detection & Encoding** → Using the `face_recognition` library (based on Dlib CNN model).
4. **Compare with Known Encodings** → Match the uploaded faces against stored encodings in `encodings/student_encodings_almost_4.json`.
5. **Mark Attendance** → Generate “Present” or “Absent” list using Pandas.
6. **Export Report** → Save results in Excel using OpenPyXL.
7. **Display or Download Report** → Flask returns the generated file via browser.

---

## ⚙️ Technologies Used

| Layer | Technology | Purpose |
|-------|-------------|----------|
| **Language** | Python 3.x | Core programming language |
| **Framework** | Flask | Web application backend |
| **Face Recognition** | face_recognition (Dlib CNN) | Detects and encodes faces |
| **Image Processing** | OpenCV | Reads & manipulates images |
| **Data Handling** | NumPy, Pandas | Numerical and tabular data |
| **Excel Reports** | OpenPyXL | Creates Excel attendance files |
| **Frontend** | HTML, CSS, Bootstrap | UI templates and responsiveness |
| **Database (Optional)** | SQLite3 | Store student data persistently |
| **Deployment** | Gunicorn, Docker, Render/Railway | Production deployment |

---

## 🧠 How Face Recognition Works

### 1. **Encoding**
Each face image is converted into a 128-number vector using a deep learning model (Dlib).  
These vectors are saved in a JSON file (`student_encodings_almost_4.json`).

Example:
```json
{
  "Alice": [-0.12, 0.04, 0.09, ...],
  "Bob": [0.05, -0.07, 0.08, ...]
}
```

### 2. **Comparison**
When a new photo is uploaded, the app:
- Detects faces.
- Encodes them (again into 128-number vectors).
- Compares them with stored encodings using Euclidean distance.

If the distance ≤ 0.6 → **It’s a match!** ✅  
Otherwise → **No match.** ❌

---

## 📂 Project Structure

```
project/
│
├── app.py                     # Main Flask application
├── requirements.txt            # List of Python dependencies
├── templates/                  # HTML files for UI (Flask templates)
│   ├── index.html
│   ├── upload.html
│   ├── admin_add_student.html
│   └── report.html
├── static/                     # CSS / JS / image assets
├── uploads/                    # Uploaded attendance photos
├── known_students/             # Reference student images
├── encodings/                  # Stored face encodings JSON
│   └── student_encodings_almost_4.json
├── reports/                    # Generated Excel attendance reports
├── wsgi.py                     # Entry point for production (Gunicorn)
├── Dockerfile                  # For Docker containerization
├── .dockerignore               # Ignored files during Docker build
└── README.md                   # Documentation
```

---

## 🧾 Setup Guide (Windows + VS Code)

### 🧩 Step 1 — Install Required Software
1. Install **Python 3.10+** from [python.org](https://www.python.org/downloads/)
   - During installation, tick ✅ *“Add Python to PATH”*
2. Install **VS Code** from [code.visualstudio.com](https://code.visualstudio.com/)
3. Install **Git** (optional but recommended)

### 🧩 Step 2 — Create a Virtual Environment
```bash
cd path	o\your\project
python -m venv venv
venv\Scriptsctivate
```

### 🧩 Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### 🧩 Step 4 — Run the Flask App
```bash
python app.py
```
Visit: **http://127.0.0.1:5200**

---

## 🧍 Adding Students and Attendance

### Step 1 — Add Student
- Go to **/admin/add_student** page.
- Enter the student’s name.
- Upload a **clear, front-facing image**.
- The app creates a 128-number encoding and saves it in `encodings/student_encodings_almost_4.json`.

### Step 2 — Upload Attendance Photo
- Go to **/upload** or main page.
- Upload a class photo.
- The system automatically detects faces and marks attendance.

### Step 3 — Download Report
- After processing, the app generates an Excel file in `/reports/`.
- File name format: `attendance_YYYY-MM-DD_HH-MM.xlsx`

---

## 🧮 Understanding the Encoding File

- **Location:** `encodings/student_encodings_almost_4.json`
- **Purpose:** Acts as a database of face encodings.
- **Content:** Maps student names → 128-number vector (face signature).

Without this file, the app can detect faces but **cannot recognize** who they are.

---

## 🖥️ Deployment Guide (Docker + Render)

### Step 1 — Add Dockerfile
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . /app
RUN apt-get update && apt-get install -y build-essential cmake libopenblas-dev liblapack-dev libjpeg-dev libboost-all-dev && rm -rf /var/lib/apt/lists/*
RUN pip install --upgrade pip && pip install -r requirements.txt
EXPOSE 5200
CMD ["gunicorn", "--bind", "0.0.0.0:5200", "wsgi:app", "--workers", "2", "--timeout", "120"]
```

### Step 2 — Run Locally with Docker
```bash
docker build -t face-attendance .
docker run -p 5200:5200 face-attendance
```

### Step 3 — Deploy on Render
1. Push your repo to GitHub.
2. Connect Render to your GitHub repo.
3. Choose **Docker** environment and set PORT to `5200`.
4. Deploy.

---

## 🧠 Model Behind face_recognition

- **Library:** `face_recognition` (built on Dlib)
- **Model Type:** Deep Convolutional Neural Network (CNN)
- **Architecture:** ResNet-based
- **Output:** 128-dimensional face embeddings
- **Accuracy:** ~99.38% (LFW benchmark)

---

## 🧾 Future Improvements

| Feature | Description |
|----------|--------------|
| ✅ Real-time camera feed | Integrate webcam or IP camera for live attendance |
| ✅ Database | Use SQLite or PostgreSQL to store student info permanently |
| ✅ Cloud storage | Store reports & images on AWS S3 |
| ✅ Authentication | Admin login to prevent unauthorized access |
| ✅ REST API | Provide attendance results as JSON for integration with other systems |
| ✅ Mobile UI | Improve responsiveness for phones and tablets |

---

## 📚 Summary

This project combines **Flask**, **Dlib**, and **Python AI libraries** to automate attendance marking through face recognition.  
It’s modular, scalable, and can easily evolve into a full-fledged web platform with database, authentication, and cloud storage integration.

---

## 📜 Credits

- **Developer:** [Your Name]
- **Libraries:** face_recognition, Flask, NumPy, Pandas, OpenPyXL
- **Model:** Dlib’s Deep CNN for Face Recognition
- **UI Framework:** Bootstrap

