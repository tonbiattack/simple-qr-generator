# Code Style and Conventions

## Language and Version
- Python 3.8+ required
- Japanese language used extensively in comments, docstrings, and user-facing text
- English used for variable names, function names, and code structure

## Code Structure
- Object-oriented design with clear separation of concerns
- Main application class: `QRGeneratorApp` with comprehensive method organization
- Private methods prefixed with underscore (`_method_name`)
- Public interface methods without underscore prefix

## Naming Conventions
- **Classes**: PascalCase (e.g., `QRGeneratorApp`, `StatusFeedbackSystem`)
- **Functions/Methods**: snake_case (e.g., `generate_qr_code`, `_handle_generate_qr`)
- **Variables**: snake_case (e.g., `qr_image`, `app_state`)
- **Constants**: Not extensively used, but follow UPPER_CASE when present

## Documentation Style
- Japanese docstrings for classes and functions
- Comprehensive inline comments explaining complex logic
- Type hints used throughout the codebase
- Error messages and user feedback in Japanese

## File Organization
- Main entry point: `main.py`
- Source code in `src/` directory
- Tests in `tests/` directory with `test_` prefix
- Comprehensive test coverage with unittest framework

## Error Handling
- Extensive error handling with user-friendly Japanese messages
- Custom error handler class with categorized error types
- Input validation with specific error messages for different scenarios

## No Formal Linting/Formatting Tools
- No evidence of black, flake8, mypy, or other formatting tools in use
- Code appears to follow PEP 8 conventions manually
- Consistent indentation and spacing throughout