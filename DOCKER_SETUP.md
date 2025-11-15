# 🐳 Docker Setup for Face Recognition Attendance System

Docker provides the **easiest way** to run this project without dealing with Windows installation issues!

## 📋 Prerequisites

1. **Install Docker Desktop for Windows**
   - Download: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer
   - Start Docker Desktop application

## 🚀 Quick Start with Docker

### Option 1: Run with Docker Compose (Recommended)

```powershell
# Navigate to project directory
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Build and run with docker-compose
docker-compose up --build

# Visit: http://localhost:5200
```

### Option 2: Run with Docker Commands

```powershell
# Navigate to project directory
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Build the Docker image
docker build -t face-attendance .

# Run the container
docker run -d -p 5200:5200 --name face-attendance-app face-attendance

# View logs
docker logs -f face-attendance-app

# Visit: http://localhost:5200
```

## 🔧 Docker Commands Reference

### Building
```powershell
# Build image
docker build -t face-attendance .

# Rebuild without cache
docker build --no-cache -t face-attendance .
```

### Running
```powershell
# Run in background
docker run -d -p 5200:5200 --name face-attendance-app face-attendance

# Run with volume mounts (persist data)
docker run -d -p 5200:5200 `
  -v ${PWD}/encodings:/app/encodings `
  -v ${PWD}/known_students:/app/known_students `
  -v ${PWD}/reports:/app/reports `
  --name face-attendance-app face-attendance
```

### Managing Containers
```powershell
# List running containers
docker ps

# List all containers
docker ps -a

# Stop container
docker stop face-attendance-app

# Start container
docker start face-attendance-app

# Remove container
docker rm face-attendance-app

# View logs
docker logs -f face-attendance-app
```

### Managing Images
```powershell
# List images
docker images

# Remove image
docker rmi face-attendance

# Remove all unused images
docker image prune -a
```

## 📦 What Docker Does

1. **Creates isolated environment** - No conflicts with your Windows system
2. **Installs all dependencies** - CMAKE, dlib, face-recognition automatically
3. **Handles compilation** - Builds dlib from source inside container
4. **Portable** - Same container works on any system

## 🔍 Verify Docker Installation

```powershell
# Check Docker version
docker --version

# Check Docker is running
docker ps

# Test Docker with hello-world
docker run hello-world
```

## 📊 Project Structure for Docker

Your Dockerfile and related files:
```
FaceRecognitionAttendance/
├── Dockerfile              # Docker build instructions
├── docker-compose.yml      # Docker Compose configuration
├── .dockerignore          # Files to exclude from Docker
├── app.py                 # Main application
├── requirements.txt       # Python dependencies
└── wsgi.py               # Production entry point
```

## 🎯 Production Deployment with Docker

### Deploy to Cloud Platforms

#### **Render.com**
1. Push code to GitHub
2. Connect Render to your repository
3. Select "Docker" as environment
4. Deploy automatically

#### **Railway.app**
```powershell
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

#### **AWS ECS / Azure Container Instances / Google Cloud Run**
- Upload Docker image to container registry
- Deploy from registry

## 🔐 Environment Variables in Docker

Create `.env` file:
```env
FLASK_SECRET_KEY=your-secret-key-here
FLASK_ENV=production
PORT=5200
```

Update `docker-compose.yml`:
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "5200:5200"
    env_file:
      - .env
    volumes:
      - ./encodings:/app/encodings
      - ./known_students:/app/known_students
      - ./reports:/app/reports
```

## 💡 Tips

1. **First build takes time** - dlib compilation takes 10-15 minutes
2. **Subsequent builds are faster** - Docker caches layers
3. **Persist data** - Use volumes to keep student data between container restarts
4. **Check logs** - Use `docker logs` to debug issues
5. **Stop before rebuild** - Stop and remove old container before rebuilding

## 🐛 Troubleshooting Docker

### Problem: Docker Desktop not starting
**Solution**: 
- Enable Hyper-V in Windows Features
- Enable WSL 2 (Windows Subsystem for Linux)
- Restart computer

### Problem: "Port 5200 is already in use"
**Solution**:
```powershell
# Use different port
docker run -d -p 5300:5200 --name face-attendance-app face-attendance

# Or stop conflicting service
netstat -ano | findstr :5200
taskkill /PID <PID> /F
```

### Problem: Build fails
**Solution**:
```powershell
# Clean build
docker system prune -a
docker build --no-cache -t face-attendance .
```

## ✅ Advantages of Docker

- ✅ **No CMAKE installation needed**
- ✅ **No Visual Studio Build Tools needed**
- ✅ **No Python environment conflicts**
- ✅ **Works on Windows, Mac, Linux**
- ✅ **Easy deployment to cloud**
- ✅ **Reproducible builds**
- ✅ **Isolated from host system**

## 🎉 Quick Test

After running Docker container:

1. Open browser: http://localhost:5200
2. Go to "Manage Students"
3. Add a student with photo
4. Go to "Mark Attendance"
5. Upload class photo
6. Download attendance report

---

**Docker is the recommended way to run this project on Windows!** 🚀
