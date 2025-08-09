# Codebase Structure

## Root Directory Structure
```
C:\apps\private-simple-qr-generator\
├── main.py                    # Main application entry point
├── requirements.txt           # Python dependencies
├── README.md                 # Project documentation (Japanese)
├── .gitignore               # Git ignore patterns
├── qr_generator.spec        # PyInstaller configuration
├── build_executable.py      # Build script for executables
├── src/                     # Source code directory
├── tests/                   # Unit tests
├── test_*.py               # Integration and verification tests
├── .claude/                # Claude configuration
├── .kiro/                  # Kiro specifications
└── .serena/                # Serena MCP configuration
```

## Source Code (src/)
```
src/
├── __init__.py
├── qr_generator_app.py      # Main application class (900+ lines)
├── qr_generator.py          # Core QR generation logic
├── clipboard_service.py     # Cross-platform clipboard operations
├── qr_display.py           # QR code display component
├── status_feedback.py      # User feedback system
├── error_handler.py        # Error handling and messages
├── models.py               # Data models (QRConfig, AppState)
├── app_controller.py       # Application controller
├── localization.py         # Localization support
├── performance_optimizer.py # Performance optimization
└── ui_polish.py           # UI enhancements
```

## Test Structure (tests/)
```
tests/
├── __init__.py
├── test_clipboard_service.py
├── test_complete_workflow.py      # Comprehensive workflow tests
├── test_complete_workflow_fixed.py
├── test_error_handler.py
├── test_input_validation_integration.py
├── test_models.py
├── test_qr_display.py
├── test_qr_generator.py
├── test_qr_generator_app.py
└── test_status_feedback.py
```

## Integration Test Files (Root)
- `test_comprehensive_integration.py` - Full system integration tests
- `test_executable.py` - Tests for built executable
- `test_final_integration.py` - Final integration verification
- `test_gui_integration.py` - GUI component integration tests
- `test_performance_verification.py` - Performance benchmarking
- `test_task*_verification.py` - Task-specific verification tests

## Key Components

### QRGeneratorApp (Main Class)
- 35+ methods for GUI management
- Comprehensive error handling and user feedback
- Real-time input validation
- Keyboard shortcuts and window management
- Integration with all service components

### Service Components
- **QRGenerator**: Core QR code generation with validation
- **ClipboardService**: Cross-platform clipboard operations
- **QRDisplayComponent**: Image display and resizing
- **StatusFeedbackSystem**: User status messages
- **ErrorHandler**: Categorized error handling with Japanese messages

### Data Models
- **QRConfig**: QR code generation configuration
- **AppState**: Application state management