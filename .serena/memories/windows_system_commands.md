# Windows System Commands

Since this project is being developed on Windows, here are the essential system commands:

## File and Directory Operations
```cmd
# List files and directories
dir
dir /a          # Show all files including hidden
dir /s          # Show subdirectories recursively

# Navigate directories
cd path\to\directory
cd ..           # Go up one directory
cd \            # Go to root directory

# Create/delete directories
mkdir dirname
rmdir dirname
rmdir /s dirname    # Remove directory and contents

# Copy/move files
copy source destination
move source destination
xcopy /s source destination    # Copy with subdirectories
```

## File Search and Text Operations
```cmd
# Find files
dir /s filename
where filename

# Search text in files (Windows equivalent of grep)
findstr "pattern" filename
findstr /s /i "pattern" *.py    # Search all .py files, case insensitive
findstr /r "regex" filename     # Use regular expressions

# View file contents
type filename
more filename    # Page by page viewing
```

## Process and System Information
```cmd
# List running processes
tasklist

# Kill processes
taskkill /im process_name.exe
taskkill /pid process_id

# System information
systeminfo
ver             # Windows version
```

## Environment and Path
```cmd
# Show environment variables
set
echo %PATH%
echo %PYTHON_PATH%

# Set environment variables (temporary)
set VARIABLE_NAME=value

# Show current directory
cd
echo %CD%
```

## Network (if needed)
```cmd
# Network information
ipconfig
ping hostname
```

## Python Virtual Environment (Windows)
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Deactivate virtual environment
deactivate
```

## Git Commands (same as Unix)
```cmd
git status
git add .
git commit -m "message"
git push
git pull
git log --oneline
```

## Notes for Development
- Use backslashes (`\`) for Windows paths
- Forward slashes (`/`) work in most contexts but backslashes are more reliable
- Use `python` command (not `python3` like on some Unix systems)
- PowerShell is available as an alternative to Command Prompt with more Unix-like commands