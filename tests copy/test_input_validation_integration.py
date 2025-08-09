"""
入力検証とエラー表示統合機能のテスト

このモジュールは、タスク10で実装された入力検証とエラー表示統合機能をテストします。
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tkinter as tk
from PIL import Image

from src.qr_generator_app import QRGeneratorApp
from src.error_handler import ErrorSeverity
from src.status_feedback import StatusType


# 共通のパッチデコレータ
def common_patches(func):
    """共通のモックパッチを適用するデコレータ"""
    return patch('src.qr_generator_app.QRDisplayComponent')(
        patch('src.qr_generator_app.StatusFeedbackSystem')(
            patch('src.qr_generator_app.ttk.Button')(
                patch('src.qr_generator_app.ttk.Entry')(
                    patch('src.qr_generator_app.ttk.Label')(
                        patch('src.qr_generator_app.ttk.Frame')(
                            patch('src.qr_generator_app.tk.Tk')(func)
                        )
                    )
                )
            )
        )
    )


class TestInputValidationIntegration(unittest.TestCase):
    """入力検証とエラー表示統合のテストケース"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        # Tkinterのルートウィンドウをモック
        self.mock_root = Mock(spec=tk.Tk)
        self.mock_root.title = Mock()
        self.mock_root.geometry = Mock()
        self.mock_root.resizable = Mock()
        self.mock_root.minsize = Mock()
        self.mock_root.columnconfigure = Mock()
        self.mock_root.rowconfigure = Mock()
        self.mock_root.bind = Mock()
        self.mock_root.update = Mock()
        self.mock_root.after = Mock()
        
        # 入力フィールドをモック
        self.mock_text_input = Mock()
        self.mock_text_input.get = Mock()
        self.mock_text_input.delete = Mock()
        self.mock_text_input.insert = Mock()
        self.mock_text_input.configure = Mock()
        self.mock_text_input.bind = Mock()
        self.mock_text_input.focus_set = Mock()
        self.mock_text_input.select_range = Mock()
        
        # ステータスシステムをモック
        self.mock_status_system = Mock()
        self.mock_status_system.show_error = Mock()
        self.mock_status_system.show_warning = Mock()
        self.mock_status_system.show_success = Mock()
        self.mock_status_system.show_info = Mock()
        self.mock_status_system.clear_status = Mock()
        self.mock_status_system.get_current_status = Mock(return_value={'type': 'info'})
    
    @common_patches
    def test_empty_input_check(self, mock_tk, mock_frame, mock_label, mock_entry, mock_button, mock_status_class, mock_qr_display_class):
        """空入力チェック機能のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        mock_qr_display_class.return_value = Mock()
        
        # 空の入力を設定
        self.mock_text_input.get.return_value = ""
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app._is_placeholder_active = True
        
        # 空入力での検証をテスト
        result = app._validate_input_for_generation("")
        
        # 検証が失敗することを確認
        self.assertFalse(result)
        
        # エラーメッセージが表示されることを確認
        self.mock_status_system.show_error.assert_called_once()
        call_args = self.mock_status_system.show_error.call_args[0]
        self.assertIn("テキストを入力してください", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_realtime_validation_valid_input(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """リアルタイム入力検証（有効な入力）のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app._is_placeholder_active = False
        
        # 有効な入力でリアルタイム検証をテスト
        app._perform_realtime_validation("有効なテキスト")
        
        # 成功メッセージが表示されることを確認
        self.mock_status_system.show_success.assert_called_once()
        call_args = self.mock_status_system.show_success.call_args[0]
        self.assertIn("入力が有効です", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_realtime_validation_invalid_input(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """リアルタイム入力検証（無効な入力）のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app._is_placeholder_active = False
        
        # 無効な入力（長すぎるテキスト）でリアルタイム検証をテスト
        long_text = "a" * 7001
        app._perform_realtime_validation(long_text)
        
        # 警告メッセージが表示されることを確認
        self.mock_status_system.show_warning.assert_called_once()
        call_args = self.mock_status_system.show_warning.call_args[0]
        self.assertIn("長すぎます", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_error_recovery_focus(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """エラー回復時のフォーカス処理のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app._is_placeholder_active = False
        
        # エラー回復のためのフォーカス処理をテスト
        app._focus_input_for_recovery()
        
        # 入力フィールドにフォーカスが設定されることを確認
        self.mock_text_input.focus_set.assert_called_once()
        
        # テキストが全選択されることを確認
        self.mock_text_input.select_range.assert_called_once_with(0, tk.END)
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_recovery_hint_empty_input(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """空入力エラーの回復ヒント提供のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        
        # 空入力エラーの回復ヒントをテスト
        app._provide_recovery_hint("テキストを入力してください")
        
        # 適切なヒントメッセージが表示されることを確認
        self.mock_status_system.show_info.assert_called_once()
        call_args = self.mock_status_system.show_info.call_args[0]
        self.assertIn("テキストを入力して", call_args[0])
        
        # フォーカスが設定されることを確認
        self.mock_text_input.focus_set.assert_called_once()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_recovery_hint_long_input(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """長すぎる入力エラーの回復ヒント提供のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        
        # 長すぎる入力エラーの回復ヒントをテスト
        app._provide_recovery_hint("入力テキストが長すぎます")
        
        # 適切なヒントメッセージが表示されることを確認
        self.mock_status_system.show_info.assert_called_once()
        call_args = self.mock_status_system.show_info.call_args[0]
        self.assertIn("短くして", call_args[0])
        
        # フォーカスが設定されることを確認
        self.mock_text_input.focus_set.assert_called_once()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_clear_input_and_reset(self, mock_qr_display_class, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """入力クリアとリセット機能のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display.clear_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app.qr_display = mock_qr_display
        
        # クリアとリセット機能をテスト
        app._clear_input_and_reset()
        
        # 入力フィールドがクリアされることを確認
        self.mock_text_input.delete.assert_called_with(0, tk.END)
        
        # QR表示がクリアされることを確認
        mock_qr_display.clear_display.assert_called_once()
        
        # ステータスがクリアされることを確認
        self.mock_status_system.clear_status.assert_called_once()
        
        # 成功メッセージが表示されることを確認
        self.mock_status_system.show_success.assert_called_once()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_final_validation_success(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """最終検証成功のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        
        # 最終検証（成功）をテスト
        app._perform_final_validation("有効なテキスト")
        
        # 成功メッセージが表示されることを確認
        self.mock_status_system.show_success.assert_called_once()
        call_args = self.mock_status_system.show_success.call_args[0]
        self.assertIn("入力が完了しました", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_final_validation_failure(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """最終検証失敗のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        
        # 最終検証（失敗）をテスト
        long_text = "a" * 7001
        app._perform_final_validation(long_text)
        
        # 警告メッセージが表示されることを確認
        self.mock_status_system.show_warning.assert_called_once()
        call_args = self.mock_status_system.show_warning.call_args[0]
        self.assertIn("長すぎます", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    def test_input_recovery_on_focus(self, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """フォーカス時の入力回復処理のテスト"""
        # モックの設定
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = self.mock_text_input
        mock_button.return_value = Mock()
        mock_status_class.return_value = self.mock_status_system
        
        # エラー状態を設定
        self.mock_status_system.get_current_status.return_value = {'type': 'error'}
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = self.mock_text_input
        app.status_system = self.mock_status_system
        app.app_state.last_error = "テストエラー"
        
        # フォーカス時の回復処理をテスト
        app._handle_input_recovery_on_focus()
        
        # 回復ヒントが表示されることを確認
        self.mock_status_system.show_info.assert_called_once()
        call_args = self.mock_status_system.show_info.call_args[0]
        self.assertIn("修正してください", call_args[0])
        
        # 遅延クリアが設定されることを確認
        self.mock_root.after.assert_called_once()


class TestInputValidationIntegrationWorkflow(unittest.TestCase):
    """入力検証統合の完全なワークフローテスト"""
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_complete_error_recovery_workflow(self, mock_qr_display_class, mock_status_class, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """完全なエラー回復ワークフローのテスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.after = Mock()
        mock_tk.return_value = mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        
        mock_text_input = Mock()
        mock_text_input.get = Mock()
        mock_text_input.delete = Mock()
        mock_text_input.insert = Mock()
        mock_text_input.configure = Mock()
        mock_text_input.bind = Mock()
        mock_text_input.focus_set = Mock()
        mock_text_input.select_range = Mock()
        mock_entry.return_value = mock_text_input
        
        mock_button.return_value = Mock()
        
        mock_status_system = Mock()
        mock_status_system.show_error = Mock()
        mock_status_system.show_success = Mock()
        mock_status_system.clear_status = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display.clear_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.root = mock_root
        app.text_input = mock_text_input
        app.status_system = mock_status_system
        app.qr_display = mock_qr_display
        
        # 1. 無効な入力でエラーが発生
        mock_text_input.get.return_value = ""
        app._is_placeholder_active = True
        result = app._validate_input_for_generation("")
        self.assertFalse(result)
        mock_status_system.show_error.assert_called()
        
        # 2. エラー回復のためのフォーカス処理
        app._focus_input_for_recovery()
        mock_text_input.focus_set.assert_called()
        
        # 3. 入力クリアとリセット
        app._clear_input_and_reset()
        mock_text_input.delete.assert_called_with(0, tk.END)
        mock_qr_display.clear_display.assert_called()
        mock_status_system.clear_status.assert_called()
        mock_status_system.show_success.assert_called()


if __name__ == '__main__':
    unittest.main()