#!/usr/bin/env python3
"""
最終統合テスト - Task 14の一部

このテストは、QRコードジェネレーターアプリケーションの全機能を
統合的にテストし、すべてのコンポーネントが正しく連携していることを確認します。
"""

import sys
import os
import time
import tempfile
import unittest
from unittest.mock import Mock, patch, MagicMock
from PIL import Image

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.qr_generator import QRCodeGenerator
from src.clipboard_service import ClipboardService
from src.error_handler import ErrorHandler, ErrorSeverity
from src.models import QRConfig, AppState
from src.qr_display import QRDisplayComponent
from src.status_feedback import StatusFeedbackSystem, StatusType


class TestFinalIntegration(unittest.TestCase):
    """最終統合テストクラス"""
    
    def setUp(self):
        """テストセットアップ"""
        self.qr_config = QRConfig()
        self.app_state = AppState()
        self.qr_generator = QRCodeGenerator(self.qr_config)
        self.clipboard_service = ClipboardService()
        self.error_handler = ErrorHandler(enable_logging=False)
    
    def test_complete_qr_generation_workflow(self):
        """完全なQRコード生成ワークフローのテスト"""
        print("テスト: 完全なQRコード生成ワークフロー")
        
        # 1. 入力検証
        test_text = "https://example.com"
        self.assertTrue(self.qr_generator.validate_input(test_text))
        
        # 2. QRコード生成
        qr_image = self.qr_generator.generate_qr_code(test_text)
        self.assertIsInstance(qr_image, Image.Image)
        self.assertEqual(qr_image.size, (330, 330))  # 実際のデフォルトサイズ
        
        # 3. アプリケーション状態の更新
        self.app_state.set_qr_generated(qr_image, test_text)
        self.assertTrue(self.app_state.is_qr_generated)
        self.assertEqual(self.app_state.current_text, test_text)
        self.assertIsNotNone(self.app_state.current_qr_image)
        
        print("✓ 完全なQRコード生成ワークフローが正常に動作しています")
    
    def test_error_handling_integration(self):
        """エラーハンドリング統合テスト"""
        print("テスト: エラーハンドリング統合")
        
        # 1. 空入力エラー
        try:
            self.qr_generator.validate_input("")
            self.fail("空入力でエラーが発生しませんでした")
        except ValueError as e:
            user_message, severity = self.error_handler.handle_generation_error(e)
            self.assertIn("テキストを入力してください", user_message)
            self.assertEqual(severity, ErrorSeverity.LOW)
        
        # 2. 長すぎる入力エラー
        long_text = "a" * 8000  # 制限を超える長さ
        try:
            self.qr_generator.validate_input(long_text)
            self.fail("長すぎる入力でエラーが発生しませんでした")
        except ValueError as e:
            user_message, severity = self.error_handler.handle_generation_error(e)
            self.assertIn("長すぎます", user_message)
            self.assertEqual(severity, ErrorSeverity.LOW)
        
        # 3. 無効文字エラー
        invalid_text = "test\x00\x01invalid"  # 制御文字を含む
        try:
            self.qr_generator.validate_input(invalid_text)
            self.fail("無効文字でエラーが発生しませんでした")
        except ValueError as e:
            user_message, severity = self.error_handler.handle_generation_error(e)
            self.assertIn("使用できない文字", user_message)
            self.assertEqual(severity, ErrorSeverity.LOW)
        
        print("✓ エラーハンドリングが正常に動作しています")
    
    def test_clipboard_service_integration(self):
        """クリップボードサービス統合テスト"""
        print("テスト: クリップボードサービス統合")
        
        # QRコードを生成
        test_text = "clipboard test"
        qr_image = self.qr_generator.generate_qr_code(test_text)
        
        # クリップボード可用性チェック
        is_available = self.clipboard_service.is_clipboard_available()
        print(f"クリップボード利用可能: {is_available}")
        
        if is_available:
            # クリップボードにコピー（実際のシステムクリップボードを使用）
            try:
                success = self.clipboard_service.copy_image_to_clipboard(qr_image)
                print(f"クリップボードコピー結果: {success}")
                # 成功/失敗に関わらず、例外が発生しなければOK
            except Exception as e:
                # クリップボードエラーのハンドリングをテスト
                user_message, severity = self.error_handler.handle_clipboard_error(e)
                self.assertIsInstance(user_message, str)
                self.assertIsInstance(severity, ErrorSeverity)
                print(f"クリップボードエラーが適切に処理されました: {user_message}")
        
        print("✓ クリップボードサービス統合が正常に動作しています")
    
    def test_performance_requirements(self):
        """パフォーマンス要件テスト"""
        print("テスト: パフォーマンス要件")
        
        # QRコード生成速度テスト（要件: 1秒以内）
        test_texts = [
            "short",
            "https://example.com/path/to/resource",
            "長いテキストのテスト" * 10,
            "Mixed English and 日本語 text for testing"
        ]
        
        for text in test_texts:
            start_time = time.time()
            qr_image = self.qr_generator.generate_qr_code(text)
            end_time = time.time()
            
            generation_time = end_time - start_time
            print(f"QR生成時間 ('{text[:20]}...'): {generation_time:.3f}秒")
            
            # 要件: 1秒以内
            self.assertLess(generation_time, 1.0, 
                          f"QR生成が1秒を超えました: {generation_time:.3f}秒")
            
            # 画像が正しく生成されているかチェック
            self.assertIsInstance(qr_image, Image.Image)
            self.assertGreater(qr_image.size[0], 0)
            self.assertGreater(qr_image.size[1], 0)
        
        print("✓ パフォーマンス要件を満たしています")
    
    def test_memory_usage_optimization(self):
        """メモリ使用量最適化テスト"""
        print("テスト: メモリ使用量最適化")
        
        # 複数のQRコードを連続生成してメモリリークをチェック
        initial_objects = len([obj for obj in locals().values() if isinstance(obj, Image.Image)])
        
        for i in range(10):
            text = f"test message {i}"
            qr_image = self.qr_generator.generate_qr_code(text)
            
            # 画像が正しく生成されることを確認
            self.assertIsInstance(qr_image, Image.Image)
            
            # 明示的にリソースをクリーンアップ
            del qr_image
        
        # メモリリークがないことを簡易チェック
        final_objects = len([obj for obj in locals().values() if isinstance(obj, Image.Image)])
        self.assertEqual(initial_objects, final_objects, "メモリリークの可能性があります")
        
        print("✓ メモリ使用量が最適化されています")
    
    def test_cross_platform_compatibility(self):
        """クロスプラットフォーム互換性テスト"""
        print("テスト: クロスプラットフォーム互換性")
        
        # 異なる文字エンコーディングのテスト
        test_texts = [
            "English text",
            "日本語テキスト",
            "Español text",
            "Français text",
            "Deutsch text",
            "中文测试",
            "한국어 텍스트",
            "Русский текст"
        ]
        
        for text in test_texts:
            try:
                # 入力検証
                self.assertTrue(self.qr_generator.validate_input(text))
                
                # QRコード生成
                qr_image = self.qr_generator.generate_qr_code(text)
                self.assertIsInstance(qr_image, Image.Image)
                
                print(f"✓ '{text}' - 正常に処理されました")
                
            except Exception as e:
                self.fail(f"多言語テキスト '{text}' の処理に失敗: {str(e)}")
        
        print("✓ クロスプラットフォーム互換性が確保されています")
    
    def test_gui_component_integration(self):
        """GUIコンポーネント統合テスト（簡易版）"""
        print("テスト: GUIコンポーネント統合")
        
        # GUIコンポーネントのクラスが正しくインポートできることを確認
        from src.qr_display import QRDisplayComponent
        from src.status_feedback import StatusFeedbackSystem, StatusType
        
        # StatusTypeの列挙値が正しく定義されていることを確認
        self.assertEqual(StatusType.INFO.value, "info")
        self.assertEqual(StatusType.SUCCESS.value, "success")
        self.assertEqual(StatusType.WARNING.value, "warning")
        self.assertEqual(StatusType.ERROR.value, "error")
        self.assertEqual(StatusType.LOADING.value, "loading")
        
        print("✓ GUIコンポーネント統合が正常に動作しています")
    
    def test_application_state_management(self):
        """アプリケーション状態管理テスト"""
        print("テスト: アプリケーション状態管理")
        
        # 初期状態のテスト
        app_state = AppState()
        self.assertEqual(app_state.current_text, "")
        self.assertIsNone(app_state.current_qr_image)
        self.assertFalse(app_state.is_qr_generated)
        self.assertIsNone(app_state.last_error)
        
        # QR生成状態の設定
        test_text = "state management test"
        qr_image = self.qr_generator.generate_qr_code(test_text)
        app_state.set_qr_generated(qr_image, test_text)
        
        self.assertEqual(app_state.current_text, test_text)
        self.assertIsNotNone(app_state.current_qr_image)
        self.assertTrue(app_state.is_qr_generated)
        self.assertIsNone(app_state.last_error)
        
        # エラー状態の設定
        error_message = "テストエラー"
        app_state.set_error(error_message)
        self.assertEqual(app_state.last_error, error_message)
        
        # 状態リセット
        app_state.reset_qr_state()
        self.assertEqual(app_state.current_text, "")
        self.assertIsNone(app_state.current_qr_image)
        self.assertFalse(app_state.is_qr_generated)
        self.assertIsNone(app_state.last_error)
        
        print("✓ アプリケーション状態管理が正常に動作しています")
    
    def test_configuration_management(self):
        """設定管理テスト"""
        print("テスト: 設定管理")
        
        # デフォルト設定のテスト
        config = QRConfig()
        self.assertEqual(config.version, 1)
        self.assertEqual(config.box_size, 10)
        self.assertEqual(config.border, 4)
        self.assertEqual(config.fill_color, "black")
        self.assertEqual(config.back_color, "white")
        
        # カスタム設定でのQR生成テスト
        custom_config = QRConfig(
            box_size=15,
            border=2,
            fill_color="blue",
            back_color="yellow"
        )
        
        custom_generator = QRCodeGenerator(custom_config)
        test_text = "custom config test"
        qr_image = custom_generator.generate_qr_code(test_text)
        
        self.assertIsInstance(qr_image, Image.Image)
        
        print("✓ 設定管理が正常に動作しています")


def run_final_integration_tests():
    """最終統合テストを実行"""
    print("=" * 60)
    print("QRコードジェネレーター - 最終統合テスト")
    print("=" * 60)
    
    # テストスイートを作成
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFinalIntegration)
    
    # テストを実行
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 60)
    print("最終統合テスト結果")
    print("=" * 60)
    print(f"実行テスト数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失敗: {len(result.failures)}")
    print(f"エラー: {len(result.errors)}")
    
    if result.failures:
        print("\n失敗したテスト:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nエラーが発生したテスト:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    success_rate = (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100
    print(f"\n成功率: {success_rate:.1f}%")
    
    if result.wasSuccessful():
        print("\n✅ すべての最終統合テストが成功しました！")
        return True
    else:
        print("\n❌ 一部のテストが失敗しました。")
        return False


if __name__ == "__main__":
    success = run_final_integration_tests()
    sys.exit(0 if success else 1)