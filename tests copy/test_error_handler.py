"""
ErrorHandlerクラスの単体テスト

このモジュールは、エラーハンドリングシステムの動作を検証するテストを提供します。
"""

import unittest
from unittest.mock import patch, MagicMock
import logging
import tempfile
import os
from src.error_handler import ErrorHandler, ErrorType, ErrorSeverity


class TestErrorHandler(unittest.TestCase):
    """ErrorHandlerクラスのテストケース"""
    
    def setUp(self):
        """各テストの前に実行される初期化処理"""
        self.error_handler = ErrorHandler(enable_logging=False)
        self.error_handler_with_logging = ErrorHandler(enable_logging=True)
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ処理"""
        # ログファイルが作成されている場合は削除
        if os.path.exists('qr_generator.log'):
            os.remove('qr_generator.log')
    
    def test_initialization_without_logging(self):
        """ログ無効でのErrorHandler初期化テスト"""
        handler = ErrorHandler(enable_logging=False)
        self.assertFalse(handler.enable_logging)
        self.assertIsNone(handler.logger)
        self.assertIsInstance(handler._error_messages, dict)
    
    def test_initialization_with_logging(self):
        """ログ有効でのErrorHandler初期化テスト"""
        handler = ErrorHandler(enable_logging=True)
        self.assertTrue(handler.enable_logging)
        self.assertIsNotNone(handler.logger)
        self.assertIsInstance(handler.logger, logging.Logger)
    
    def test_handle_generation_error_value_error_empty_input(self):
        """空入力のValueErrorハンドリングテスト"""
        error = ValueError("入力テキストが空です。QRコードを生成するにはテキストを入力してください")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("テキストを入力してください", message)
        self.assertEqual(severity, ErrorSeverity.LOW)
        self.assertIn("テキスト入力フィールドに内容を入力", message)
    
    def test_handle_generation_error_value_error_input_too_long(self):
        """入力長すぎエラーのValueErrorハンドリングテスト"""
        error = ValueError("入力テキストが長すぎます。最大7000文字まで対応しています")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("入力テキストが長すぎます", message)
        self.assertEqual(severity, ErrorSeverity.LOW)
        self.assertIn("7000文字以下に短縮", message)
    
    def test_handle_generation_error_value_error_invalid_characters(self):
        """無効文字エラーのValueErrorハンドリングテスト"""
        error = ValueError("入力に無効な制御文字が含まれています")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("使用できない文字が含まれています", message)
        self.assertEqual(severity, ErrorSeverity.LOW)
        self.assertIn("特殊文字や制御文字を削除", message)
    
    def test_handle_generation_error_value_error_invalid_input_type(self):
        """無効入力タイプのValueErrorハンドリングテスト"""
        error = ValueError("入力はテキスト（文字列）である必要があります")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("有効なテキストを入力してください", message)
        self.assertEqual(severity, ErrorSeverity.LOW)
        self.assertIn("文字列形式のテキストを入力", message)
    
    def test_handle_generation_error_value_error_config(self):
        """設定エラーのValueErrorハンドリングテスト"""
        error = ValueError("QRコードのバージョンは1から40の間である必要があります")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("QRコード設定に問題があります", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("設定をデフォルトに戻して", message)
    
    def test_handle_generation_error_runtime_error_generation(self):
        """QR生成RuntimeErrorハンドリングテスト"""
        error = RuntimeError("QRコードの生成中にエラーが発生しました: test error")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("QRコードの生成中に問題が発生しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("アプリケーションを再起動", message)
    
    def test_handle_generation_error_runtime_error_image_processing(self):
        """画像処理RuntimeErrorハンドリングテスト"""
        error = RuntimeError("Image processing failed")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("画像の処理中に問題が発生しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("もう一度QRコードを生成", message)
    
    def test_handle_generation_error_memory_error(self):
        """MemoryErrorハンドリングテスト"""
        error = MemoryError("Out of memory")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("メモリが不足しています", message)
        self.assertEqual(severity, ErrorSeverity.HIGH)
        self.assertIn("他のアプリケーションを閉じて", message)
    
    def test_handle_generation_error_unknown_error(self):
        """未知のエラーハンドリングテスト"""
        error = TypeError("Unknown error type")
        
        message, severity = self.error_handler.handle_generation_error(error)
        
        self.assertIn("予期しないエラーが発生しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("アプリケーションを再起動", message)
    
    def test_handle_clipboard_error_runtime_error_unavailable(self):
        """クリップボード利用不可RuntimeErrorハンドリングテスト"""
        error = RuntimeError("クリップボード機能は利用できません")
        
        message, severity = self.error_handler.handle_clipboard_error(error)
        
        self.assertIn("クリップボード機能が利用できません", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("システムの設定を確認", message)
    
    def test_handle_clipboard_error_runtime_error_access_denied(self):
        """クリップボードアクセス拒否RuntimeErrorハンドリングテスト"""
        error = RuntimeError("クリップボードへのアクセスが拒否されました")
        
        message, severity = self.error_handler.handle_clipboard_error(error)
        
        self.assertIn("クリップボードへのアクセスが拒否されました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("アクセス権限を付与", message)
    
    def test_handle_clipboard_error_runtime_error_operation_failed(self):
        """クリップボード操作失敗RuntimeErrorハンドリングテスト"""
        error = RuntimeError("Clipboard operation failed")
        
        message, severity = self.error_handler.handle_clipboard_error(error)
        
        self.assertIn("クリップボードへのコピーに失敗しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("しばらく待ってから再度", message)
    
    def test_handle_clipboard_error_value_error(self):
        """クリップボードValueErrorハンドリングテスト"""
        error = ValueError("有効なPIL画像オブジェクトを提供してください")
        
        message, severity = self.error_handler.handle_clipboard_error(error)
        
        self.assertIn("画像をクリップボードにコピーできませんでした", message)
        self.assertEqual(severity, ErrorSeverity.LOW)
        self.assertIn("画像を再生成してから", message)
    
    def test_handle_clipboard_error_unknown_error(self):
        """クリップボード未知エラーハンドリングテスト"""
        error = TypeError("Unknown clipboard error")
        
        message, severity = self.error_handler.handle_clipboard_error(error)
        
        self.assertIn("クリップボードへのコピーに失敗しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("しばらく待ってから再度", message)
    
    def test_handle_gui_error(self):
        """GUIエラーハンドリングテスト"""
        error = Exception("GUI error occurred")
        
        message, severity = self.error_handler.handle_gui_error(error)
        
        self.assertIn("画面表示に問題が発生しました", message)
        self.assertEqual(severity, ErrorSeverity.MEDIUM)
        self.assertIn("アプリケーションを再起動", message)
    
    def test_get_error_info_existing_key(self):
        """既存エラーキーの情報取得テスト"""
        error_info = self.error_handler.get_error_info("empty_input")
        
        self.assertIsNotNone(error_info)
        self.assertIn("user_message", error_info)
        self.assertIn("technical_message", error_info)
        self.assertIn("suggestion", error_info)
        self.assertIn("テキストを入力してください", error_info["user_message"])
    
    def test_get_error_info_nonexistent_key(self):
        """存在しないエラーキーの情報取得テスト"""
        error_info = self.error_handler.get_error_info("nonexistent_key")
        
        self.assertIsNone(error_info)
    
    def test_format_error_for_display(self):
        """エラー表示フォーマットテスト"""
        user_message = "テストエラーメッセージ"
        
        # 各重要度レベルのテスト
        formatted_low = self.error_handler.format_error_for_display(user_message, ErrorSeverity.LOW)
        self.assertIn("【注意】", formatted_low)
        self.assertIn(user_message, formatted_low)
        
        formatted_medium = self.error_handler.format_error_for_display(user_message, ErrorSeverity.MEDIUM)
        self.assertIn("【エラー】", formatted_medium)
        self.assertIn(user_message, formatted_medium)
        
        formatted_high = self.error_handler.format_error_for_display(user_message, ErrorSeverity.HIGH)
        self.assertIn("【重要なエラー】", formatted_high)
        self.assertIn(user_message, formatted_high)
        
        formatted_critical = self.error_handler.format_error_for_display(user_message, ErrorSeverity.CRITICAL)
        self.assertIn("【致命的エラー】", formatted_critical)
        self.assertIn(user_message, formatted_critical)
    
    @patch('logging.getLogger')
    def test_logging_methods_with_logger(self, mock_get_logger):
        """ログ記録メソッドのテスト（ログ有効時）"""
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        
        handler = ErrorHandler(enable_logging=True)
        handler.logger = mock_logger
        
        # 各ログレベルのテスト
        handler.log_info("Info message")
        mock_logger.info.assert_called_with("Info message")
        
        handler.log_warning("Warning message")
        mock_logger.warning.assert_called_with("Warning message")
        
        handler.log_error("Error message")
        mock_logger.error.assert_called_with("Error message")
    
    def test_logging_methods_without_logger(self):
        """ログ記録メソッドのテスト（ログ無効時）"""
        # ログ無効時はエラーが発生しないことを確認
        try:
            self.error_handler.log_info("Info message")
            self.error_handler.log_warning("Warning message")
            self.error_handler.log_error("Error message")
        except Exception as e:
            self.fail(f"ログ無効時にログメソッドでエラーが発生しました: {e}")
    
    @patch('logging.getLogger')
    def test_error_handling_with_logging(self, mock_get_logger):
        """エラーハンドリング時のログ記録テスト"""
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        
        handler = ErrorHandler(enable_logging=True)
        handler.logger = mock_logger
        
        # QR生成エラーのログ記録テスト
        error = ValueError("Test error")
        handler.handle_generation_error(error)
        mock_logger.error.assert_called()
        
        # クリップボードエラーのログ記録テスト
        error = RuntimeError("Clipboard error")
        handler.handle_clipboard_error(error)
        mock_logger.error.assert_called()
        
        # GUIエラーのログ記録テスト
        error = Exception("GUI error")
        handler.handle_gui_error(error)
        mock_logger.error.assert_called()
    
    def test_error_messages_completeness(self):
        """エラーメッセージの完全性テスト"""
        required_keys = [
            "empty_input", "input_too_long", "invalid_characters", "invalid_input_type",
            "qr_library_error", "qr_config_error", "image_processing_error", "memory_error",
            "clipboard_unavailable", "clipboard_access_denied", "clipboard_format_error",
            "clipboard_operation_failed", "unknown_error"
        ]
        
        for key in required_keys:
            with self.subTest(key=key):
                error_info = self.error_handler._error_messages.get(key)
                self.assertIsNotNone(error_info, f"エラーキー '{key}' が見つかりません")
                self.assertIn("user_message", error_info)
                self.assertIn("technical_message", error_info)
                self.assertIn("suggestion", error_info)
                
                # メッセージが空でないことを確認
                self.assertTrue(error_info["user_message"].strip())
                self.assertTrue(error_info["technical_message"].strip())
                self.assertTrue(error_info["suggestion"].strip())


if __name__ == '__main__':
    unittest.main()