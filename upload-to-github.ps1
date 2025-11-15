# GitHub Upload Script - Face Recognition Attendance System
# Run this script to create repository and push all files

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "GitHub Upload - Face Recognition Attendance" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Set aliases for Git and GitHub CLI
Set-Alias git "C:\Program Files\Git\bin\git.exe"
Set-Alias gh "C:\Program Files\GitHub CLI\gh.exe"

# Step 1: Check authentication
Write-Host "Step 1: Checking GitHub authentication..." -ForegroundColor Yellow
$authStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Not authenticated. Logging in to GitHub..." -ForegroundColor Red
    Write-Host ""
    Write-Host "A browser window will open. Please:" -ForegroundColor Yellow
    Write-Host "  1. Copy the one-time code shown" -ForegroundColor Yellow
    Write-Host "  2. Press Enter to open browser" -ForegroundColor Yellow
    Write-Host "  3. Login and paste the code" -ForegroundColor Yellow
    Write-Host "  4. Authorize GitHub CLI" -ForegroundColor Yellow
    Write-Host ""
    
    gh auth login --web --git-protocol https
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Authentication successful!" -ForegroundColor Green
    } else {
        Write-Host "❌ Authentication failed. Please try again." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✅ Already authenticated!" -ForegroundColor Green
}

Write-Host ""

# Step 2: Create GitHub repository
Write-Host "Step 2: Creating GitHub repository..." -ForegroundColor Yellow

$repoName = "face-recognition-attendance"
$description = "🎯 AI-powered face recognition attendance system with unknown face detection, quick enrollment, and automated email notifications"

Write-Host "Repository name: $repoName" -ForegroundColor Cyan
Write-Host "Description: $description" -ForegroundColor Cyan
Write-Host ""

# Check if repository already exists
$repoCheck = gh repo view $repoName 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "⚠️  Repository '$repoName' already exists!" -ForegroundColor Yellow
    $continue = Read-Host "Do you want to push to existing repo? (y/n)"
    if ($continue -ne 'y') {
        Write-Host "❌ Aborted." -ForegroundColor Red
        exit 1
    }
} else {
    # Create new repository
    Write-Host "Creating new public repository..." -ForegroundColor Cyan
    gh repo create $repoName --public --description $description --source=. --push=false
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Repository created successfully!" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to create repository." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""

# Step 3: Add remote and push
Write-Host "Step 3: Pushing files to GitHub..." -ForegroundColor Yellow

# Get GitHub username
$username = gh api user --jq .login

if ($username) {
    Write-Host "GitHub username: $username" -ForegroundColor Cyan
    $remoteUrl = "https://github.com/$username/$repoName.git"
    
    # Remove existing remote if present
    git remote remove origin 2>$null
    
    # Add remote
    Write-Host "Adding remote: $remoteUrl" -ForegroundColor Cyan
    git remote add origin $remoteUrl
    
    # Push to GitHub
    Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
    git push -u origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "============================================" -ForegroundColor Green
        Write-Host "✅ SUCCESS! Repository uploaded!" -ForegroundColor Green
        Write-Host "============================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "🌐 Your repository: https://github.com/$username/$repoName" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "📊 Repository includes:" -ForegroundColor Yellow
        Write-Host "  • 54 files committed" -ForegroundColor White
        Write-Host "  • 11,992+ lines of code" -ForegroundColor White
        Write-Host "  • 3 application versions" -ForegroundColor White
        Write-Host "  • Complete documentation" -ForegroundColor White
        Write-Host "  • Face recognition system" -ForegroundColor White
        Write-Host "  • Email notifications" -ForegroundColor White
        Write-Host "  • Unknown face detection" -ForegroundColor White
        Write-Host ""
        
        # Open repository in browser
        $openBrowser = Read-Host "Open repository in browser? (y/n)"
        if ($openBrowser -eq 'y') {
            Start-Process "https://github.com/$username/$repoName"
        }
    } else {
        Write-Host "❌ Failed to push to GitHub." -ForegroundColor Red
        Write-Host "This might happen if:" -ForegroundColor Yellow
        Write-Host "  • Repository already has commits" -ForegroundColor Yellow
        Write-Host "  • Network connection issues" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Try: git push -u origin main --force" -ForegroundColor Cyan
        exit 1
    }
} else {
    Write-Host "❌ Could not determine GitHub username." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🎉 All done! Happy coding!" -ForegroundColor Green
