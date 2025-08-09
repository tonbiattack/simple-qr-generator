# Suggested Commands for Development

## Application Execution
```bash
# Run the main application
python main.py

# Run from source directory (if needed)
python -m src.qr_generator_app
```

## Testing Commands
```bash
# Run all tests
python -m unittest discover tests/

# Run specific test modules
python -m unittest tests.test_complete_workflow
python -m unittest tests.test_qr_generator_app
python -m unittest tests.test_qr_generator

# Run integration tests
python test_comprehensive_integration.py
python test_final_integration.py
python test_gui_integration.py

# Run performance tests
python test_performance_verification.py

# Run task-specific verification tests
python test_task10_verification.py
python test_task11_verification.py
python test_task12_verification.py
```

## Building Executable
```bash
# Install PyInstaller (if not already installed)
pip install pyinstaller

# Build using the build script (recommended)
python build_executable.py

# Manual build with PyInstaller
pyinstaller --clean qr_generator.spec

# Test the built executable
python test_executable.py
```

## Dependency Management
```bash
# Install dependencies
pip install -r requirements.txt

# Create virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# Create virtual environment (macOS/Linux)
python -m venv venv
source venv/bin/activate
```

## Windows-Specific Commands (since platform is Windows)
```cmd
# Directory listing
dir

# Change directory
cd path\to\directory

# Find files
dir /s filename

# Search in files (using findstr - Windows equivalent of grep)
findstr /s /i "pattern" *.py
```

## Git Commands
```bash
# Standard git operations
git status
git add .
git commit -m "message"
git push
git pull
```