# Private Simple QR Generator - Project Overview

## Purpose
A simple, lightweight QR code generation tool built with Python and Tkinter. The application allows users to:
- Generate QR codes from input text instantly
- Display QR codes in the application window  
- Copy generated QR codes to clipboard
- Distribute as standalone executable files for Windows

## Tech Stack
- **Language**: Python 3.8+
- **GUI Framework**: Tkinter (standard library)
- **Core Libraries**:
  - `qrcode[pil]==7.4.2` - QR code generation
  - `Pillow==10.0.1` - Image processing
  - `pyperclip==1.8.2` - Clipboard operations
  - `pywin32>=223` (Windows only) - Windows-specific clipboard functionality
  - `pasteboard>=1.0` (macOS only) - macOS clipboard support

## Architecture
- **Main Entry Point**: `main.py` - imports and runs the application
- **Core Application**: `src/qr_generator_app.py` - Main application class with GUI
- **Modular Components**:
  - `src/qr_generator.py` - QR code generation logic
  - `src/clipboard_service.py` - Cross-platform clipboard operations
  - `src/qr_display.py` - QR code display component
  - `src/status_feedback.py` - User feedback system
  - `src/error_handler.py` - Error handling and user messages
  - `src/models.py` - Data models (QRConfig, AppState)
  - Other supporting modules for localization, performance, UI polish

## Distribution
- Uses PyInstaller for creating standalone executables
- Configuration in `qr_generator.spec`
- Build script: `build_executable.py`
- Supports Windows, macOS, and Linux distributions