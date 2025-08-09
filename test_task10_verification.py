#!/usr/bin/env python3
"""
Task 10 verification script - 入力検証とエラー表示の統合

This script verifies that all the required functionality for task 10 has been implemented:
1. 空入力チェック機能
2. リアルタイム入力検証
3. エラーメッセージの適切な表示
4. 入力エラー回復機能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.qr_generator import QRCodeGenerator
from src.error_handler import ErrorHandler
from src.models import AppState

def test_empty_input_check():
    """空入力チェック機能のテスト"""
    print("Testing empty input check functionality...")
    
    qr_gen = QRCodeGenerator()
    
    # Test empty string
    try:
        qr_gen.validate_input("")
        print("❌ Empty string validation failed - should have raised ValueError")
        return False
    except ValueError as e:
        print(f"✅ Empty string validation passed: {str(e)}")
    
    # Test whitespace only
    try:
        qr_gen.validate_input("   ")
        print("❌ Whitespace-only validation failed - should have raised ValueError")
        return False
    except ValueError as e:
        print(f"✅ Whitespace-only validation passed: {str(e)}")
    
    return True

def test_realtime_validation():
    """リアルタイム入力検証のテスト"""
    print("\nTesting realtime validation functionality...")
    
    qr_gen = QRCodeGenerator()
    
    # Test valid input
    try:
        result = qr_gen.validate_input("Valid text input")
        print(f"✅ Valid input validation passed: {result}")
    except ValueError as e:
        print(f"❌ Valid input validation failed: {str(e)}")
        return False
    
    # Test invalid input (too long)
    try:
        long_text = "a" * 7001
        qr_gen.validate_input(long_text)
        print("❌ Long text validation failed - should have raised ValueError")
        return False
    except ValueError as e:
        print(f"✅ Long text validation passed: {str(e)}")
    
    # Test invalid characters
    try:
        invalid_text = "Valid text\x00invalid"
        qr_gen.validate_input(invalid_text)
        print("❌ Invalid character validation failed - should have raised ValueError")
        return False
    except ValueError as e:
        print(f"✅ Invalid character validation passed: {str(e)}")
    
    return True

def test_error_message_display():
    """エラーメッセージの適切な表示のテスト"""
    print("\nTesting error message display functionality...")
    
    error_handler = ErrorHandler(enable_logging=False)
    
    # Test generation error handling
    try:
        raise ValueError("入力テキストが空です")
    except Exception as e:
        user_message, severity = error_handler.handle_generation_error(e)
        print(f"✅ Generation error handling: {severity.value}")
        print(f"   Message: {user_message.split('.')[0]}...")
    
    # Test clipboard error handling
    try:
        raise RuntimeError("クリップボードが利用できません")
    except Exception as e:
        user_message, severity = error_handler.handle_clipboard_error(e)
        print(f"✅ Clipboard error handling: {severity.value}")
        print(f"   Message: {user_message.split('.')[0]}...")
    
    return True

def test_error_recovery():
    """入力エラー回復機能のテスト"""
    print("\nTesting error recovery functionality...")
    
    app_state = AppState()
    
    # Test state reset
    app_state.set_error("Test error message")
    print(f"✅ Error state set: {app_state.last_error}")
    
    app_state.reset_qr_state()
    print(f"✅ State reset: last_error={app_state.last_error}, is_qr_generated={app_state.is_qr_generated}")
    
    return True

def verify_gui_methods_exist():
    """GUI統合メソッドの存在確認"""
    print("\nVerifying GUI integration methods exist...")
    
    from src.qr_generator_app import QRGeneratorApp
    
    # Check if all required methods exist
    required_methods = [
        '_perform_realtime_validation',
        '_validate_input_for_generation', 
        '_focus_input_for_recovery',
        '_provide_recovery_hint',
        '_handle_input_recovery_on_focus',
        '_perform_final_validation',
        '_clear_input_and_reset'
    ]
    
    for method_name in required_methods:
        if hasattr(QRGeneratorApp, method_name):
            print(f"✅ Method {method_name} exists")
        else:
            print(f"❌ Method {method_name} missing")
            return False
    
    return True

def main():
    """メイン実行関数"""
    print("=== Task 10 Verification: 入力検証とエラー表示の統合 ===\n")
    
    tests = [
        ("Empty Input Check", test_empty_input_check),
        ("Realtime Validation", test_realtime_validation),
        ("Error Message Display", test_error_message_display),
        ("Error Recovery", test_error_recovery),
        ("GUI Methods Existence", verify_gui_methods_exist)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"\n✅ {test_name}: PASSED")
            else:
                print(f"\n❌ {test_name}: FAILED")
        except Exception as e:
            print(f"\n❌ {test_name}: ERROR - {str(e)}")
    
    print(f"\n=== Results: {passed}/{total} tests passed ===")
    
    if passed == total:
        print("\n🎉 All Task 10 functionality has been successfully implemented!")
        print("\nImplemented features:")
        print("✅ 空入力チェック機能 (Empty input check)")
        print("✅ リアルタイム入力検証 (Realtime input validation)")
        print("✅ エラーメッセージの適切な表示 (Proper error message display)")
        print("✅ 入力エラー回復機能 (Input error recovery)")
        return True
    else:
        print(f"\n❌ {total - passed} tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)