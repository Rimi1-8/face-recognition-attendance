# GitHub Upload Guide - Face Recognition Attendance System

## 📋 Prerequisites

Before uploading to GitHub, you need:
1. ✅ Git installed on your computer
2. ✅ GitHub account created
3. ✅ GitHub repository created

---

## Step 1: Install Git (if not installed)

### Check if Git is installed:
```powershell
git --version
```

### If not installed, download and install Git:
- **Windows:** https://git-scm.com/download/win
- **Linux:** `sudo apt-get install git`
- **Mac:** `brew install git`

After installation, restart your terminal/PowerShell.

---

## Step 2: Configure Git (First time only)

```powershell
# Set your name and email (use your GitHub account email)
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"

# Verify configuration
git config --list
```

---

## Step 3: Create New GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `face-recognition-attendance`
3. Description: `AI-powered attendance system using face recognition with OpenCV & FaceNet`
4. Visibility: **Public** (or Private if preferred)
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click **"Create repository"**

GitHub will show you commands - **keep this page open**, we'll use it in Step 5.

---

## Step 4: Initialize Git and Add Files

Open PowerShell in your project folder and run:

```powershell
# Navigate to project folder
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Initialize Git repository
git init

# Add all files to staging
git add .

# Check what will be committed (optional)
git status

# Commit with message
git commit -m "Initial commit: Face Recognition Attendance System with Unknown Face Detection and Email Notifications"
```

---

## Step 5: Connect to GitHub and Push

Replace `YOUR-USERNAME` and `YOUR-REPO-NAME` with your actual GitHub details:

```powershell
# Add remote repository
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git

# Verify remote was added
git remote -v

# Push to GitHub (first time)
git branch -M main
git push -u origin main
```

**Example:**
```powershell
git remote add origin https://github.com/johndoe/face-recognition-attendance.git
git push -u origin main
```

### If prompted for credentials:
- **Username:** Your GitHub username
- **Password:** Use a Personal Access Token (not your password!)

---

## Step 6: Create Personal Access Token (if needed)

If GitHub asks for a password and rejects it, you need a token:

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Note: `Git operations`
4. Expiration: Choose duration (90 days or custom)
5. Select scopes: Check **`repo`** (full control of private repositories)
6. Click **"Generate token"**
7. **COPY THE TOKEN** - you won't see it again!
8. Use this token as your password when pushing

---

## Complete PowerShell Commands (Copy & Run)

```powershell
# Navigate to project
cd c:\Users\User\Documents\FaceRecognitionAttendance

# Initialize Git
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Face Recognition Attendance System

Features:
- OpenCV LBPH and FaceNet face recognition
- Unknown face detection with quick-add functionality
- Automated show cause emails to absent students
- Web-based interface (mobile & desktop)
- Excel attendance reports
- Three application versions for different needs"

# Add remote (CHANGE THIS TO YOUR REPO URL!)
git remote add origin https://github.com/YOUR-USERNAME/face-recognition-attendance.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Alternative: Upload via GitHub Desktop

If command line is difficult, use GitHub Desktop:

1. Download: https://desktop.github.com/
2. Install and sign in with GitHub account
3. Click **"Add"** → **"Add existing repository"**
4. Browse to: `c:\Users\User\Documents\FaceRecognitionAttendance`
5. Click **"Publish repository"**
6. Choose name, description, and visibility
7. Click **"Publish repository"**

---

## Alternative: Upload via GitHub Web Interface

For a quick upload without Git:

1. Go to: https://github.com/new
2. Create new repository
3. After creation, click **"uploading an existing file"**
4. Drag and drop ALL files from your project folder
5. Add commit message
6. Click **"Commit changes"**

**Note:** This method is slower and doesn't preserve Git history.

---

## Step 7: Verify Upload

After pushing, visit your repository:
```
https://github.com/YOUR-USERNAME/YOUR-REPO-NAME
```

You should see:
- ✅ All Python files (app_*.py)
- ✅ All templates (templates/*.html)
- ✅ Static files (static/css/*.css)
- ✅ Documentation files (*.md)
- ✅ Requirements files (requirements*.txt)
- ✅ README.md displayed on homepage
- ✅ Empty folders with .gitkeep files

---

## Step 8: Add Repository Description and Topics

On your GitHub repository page:

1. Click **"⚙️ Settings"** (if you own the repo)
2. Or click "Edit" next to description (all users)

### Suggested Description:
```
🎯 AI-powered face recognition attendance system with unknown face detection, quick student enrollment, and automated email notifications. Built with Python, Flask, OpenCV & FaceNet.
```

### Suggested Topics (tags):
```
face-recognition
attendance-system
opencv
python
flask
facenet
machine-learning
deep-learning
computer-vision
ai
web-application
education
opencv-python
facial-recognition
attendance-tracking
```

---

## Step 9: Create a Great README Badge (Optional)

Add badges to your README.md to make it look professional:

```markdown
# Face Recognition Attendance System

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.1.2-green.svg)
![OpenCV](https://img.shields.io/badge/opencv-4.8.1-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)
```

---

## Troubleshooting

### Error: "fatal: not a git repository"
```powershell
# You're not in the right folder
cd c:\Users\User\Documents\FaceRecognitionAttendance
git init
```

### Error: "remote origin already exists"
```powershell
# Remove old remote and add new one
git remote remove origin
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
```

### Error: "failed to push some refs"
```powershell
# Pull first, then push
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Error: "Support for password authentication was removed"
- You need a Personal Access Token (see Step 6)
- Or use SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### Large files warning
If you get warnings about large files:
```powershell
# Check file sizes
git ls-files | xargs ls -lh

# Remove large files from git
git rm --cached path/to/large/file
echo "path/to/large/file" >> .gitignore
git add .gitignore
git commit --amend --no-edit
```

---

## Future Updates

After initial upload, to push updates:

```powershell
# Add changed files
git add .

# Commit with message
git commit -m "Update: Added new feature"

# Push to GitHub
git push
```

---

## Quick Command Reference

```powershell
# Check status
git status

# Add all changes
git add .

# Commit changes
git commit -m "Your message"

# Push to GitHub
git push

# Pull from GitHub
git pull

# View remotes
git remote -v

# View commit history
git log --oneline
```

---

## 📞 Need Help?

- **Git Documentation:** https://git-scm.com/doc
- **GitHub Guides:** https://guides.github.com/
- **GitHub CLI:** https://cli.github.com/ (alternative to web interface)

---

## ✅ Checklist

Before uploading, ensure:

- [ ] Git is installed (`git --version` works)
- [ ] Git is configured (name and email set)
- [ ] GitHub repository created
- [ ] .gitignore file present and correct
- [ ] .gitkeep files in empty directories
- [ ] No sensitive data (passwords, tokens) in code
- [ ] All documentation files updated
- [ ] README.md is comprehensive
- [ ] requirements.txt files are accurate

---

## 🎉 Success!

Once uploaded, share your repository:
```
https://github.com/YOUR-USERNAME/face-recognition-attendance
```

Your project is now available to:
- ✅ Clone and use by others
- ✅ Contribute via pull requests
- ✅ Star and fork
- ✅ Track issues and discussions
- ✅ Deploy to cloud platforms

**Congratulations on sharing your Face Recognition Attendance System with the world! 🚀**
