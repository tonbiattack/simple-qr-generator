"""
QRGeneratorAppクラスのテスト

このモジュールは、QRGeneratorAppクラスの基本的な機能をテストします。
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tkinter as tk
from PIL import Image

from src.qr_generator_app import QRGeneratorApp
from src.models import QRConfig, AppState
from src.error_handler import ErrorSeverity


class TestQRGeneratorApp(unittest.TestCase):
    """QRGeneratorAppクラスのテストケース"""
    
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
        self.mock_root.mainloop = Mock()
        self.mock_root.quit = Mock()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_initialization(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """アプリケーションの初期化をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        
        # 基本的な初期化が行われることを確認
        self.assertIsNotNone(app.app_state)
        self.assertIsNotNone(app.qr_config)
        self.assertIsNotNone(app.qr_generator)
        self.assertIsNotNone(app.clipboard_service)
        self.assertIsNotNone(app.error_handler)
        
        # Tkinterウィンドウの設定が呼ばれることを確認
        mock_tk.assert_called_once()
        self.mock_root.title.assert_called_once_with("Private Simple QR Generator")
        self.mock_root.geometry.assert_called_once_with("500x600")
        self.mock_root.resizable.assert_called_once_with(True, True)
        self.mock_root.minsize.assert_called_once_with(400, 500)
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_get_input_text_with_placeholder(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """プレースホルダーがアクティブな時の入力テキスト取得をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry_instance = Mock()
        mock_entry_instance.get.return_value = "例: https://example.com または テキストメッセージ"
        mock_entry_instance.insert = Mock()
        mock_entry_instance.configure = Mock()
        mock_entry_instance.bind = Mock()
        mock_entry.return_value = mock_entry_instance
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = mock_entry_instance
        app._is_placeholder_active = True
        
        # プレースホルダーがアクティブな時は空文字を返すことを確認
        result = app._get_input_text()
        self.assertEqual(result, "")
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_get_input_text_with_actual_text(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """実際のテキストが入力されている時の入力テキスト取得をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry_instance = Mock()
        mock_entry_instance.get.return_value = "  テストテキスト  "
        mock_entry_instance.insert = Mock()
        mock_entry_instance.configure = Mock()
        mock_entry_instance.bind = Mock()
        mock_entry.return_value = mock_entry_instance
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = mock_entry_instance
        app._is_placeholder_active = False
        
        # 実際のテキストが返されることを確認（トリムされる）
        result = app._get_input_text()
        self.assertEqual(result, "テストテキスト")
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_update_button_states_with_text(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """テキストがある時のボタン状態更新をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry_instance = Mock()
        mock_entry_instance.get.return_value = "テストテキスト"
        mock_entry_instance.insert = Mock()
        mock_entry_instance.configure = Mock()
        mock_entry_instance.bind = Mock()
        mock_entry.return_value = mock_entry_instance
        
        mock_generate_button = Mock()
        mock_copy_button = Mock()
        mock_button.side_effect = [mock_generate_button, mock_copy_button]
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = mock_entry_instance
        app.generate_button = mock_generate_button
        app.copy_button = mock_copy_button
        app._is_placeholder_active = False
        
        # ボタン状態を更新
        app._update_button_states()
        
        # 生成ボタンが有効になることを確認
        mock_generate_button.configure.assert_called_with(state=tk.NORMAL)
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_update_button_states_without_text(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """テキストがない時のボタン状態更新をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry_instance = Mock()
        mock_entry_instance.get.return_value = ""
        mock_entry_instance.insert = Mock()
        mock_entry_instance.configure = Mock()
        mock_entry_instance.bind = Mock()
        mock_entry.return_value = mock_entry_instance
        
        mock_generate_button = Mock()
        mock_copy_button = Mock()
        mock_button.side_effect = [mock_generate_button, mock_copy_button]
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.text_input = mock_entry_instance
        app.generate_button = mock_generate_button
        app.copy_button = mock_copy_button
        app._is_placeholder_active = True
        
        # ボタン状態を更新
        app._update_button_states()
        
        # 生成ボタンが無効になることを確認
        mock_generate_button.configure.assert_called_with(state=tk.DISABLED)
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_show_status(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """ステータス表示機能をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = Mock()
        mock_button.return_value = Mock()
        
        mock_status_label = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.status_label = mock_status_label
        
        # ステータスを表示
        app._show_status("テストメッセージ", "red")
        
        # ステータスラベルが更新されることを確認
        mock_status_label.configure.assert_called_once_with(
            text="テストメッセージ", 
            foreground="red"
        )
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.messagebox')
    def test_show_error_message_high_severity(self, mock_messagebox, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """高重要度エラーメッセージ表示をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = Mock()
        mock_button.return_value = Mock()
        
        mock_status_label = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.status_label = mock_status_label
        
        # 高重要度エラーを表示
        app._show_error_message("重要なエラーメッセージ", ErrorSeverity.HIGH)
        
        # エラーダイアログが表示されることを確認
        mock_messagebox.showerror.assert_called_once_with("エラー", "重要なエラーメッセージ")
        
        # ステータスバーも更新されることを確認
        mock_status_label.configure.assert_called_once_with(
            text="エラーが発生しました", 
            foreground="red"
        )
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.messagebox')
    def test_show_error_message_low_severity(self, mock_messagebox, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """低重要度エラーメッセージ表示をテスト"""
        # Tkinterコンポーネントをモック
        mock_tk.return_value = self.mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = Mock()
        mock_button.return_value = Mock()
        
        mock_status_label = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        app.status_label = mock_status_label
        
        # 低重要度エラーを表示
        app._show_error_message("軽微なエラーメッセージ\n詳細情報", ErrorSeverity.LOW)
        
        # エラーダイアログは表示されないことを確認
        mock_messagebox.showerror.assert_not_called()
        mock_messagebox.showwarning.assert_not_called()
        
        # ステータスバーのみ更新されることを確認
        mock_status_label.configure.assert_called_with(
            text="軽微なエラーメッセージ", 
            foreground="red"
        )


class TestQRGeneratorAppIntegration(unittest.TestCase):
    """QRGeneratorAppの統合テスト"""
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    def test_app_state_integration(self, mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """アプリケーション状態との統合をテスト"""
        # Tkinterコンポーネントをモック
        mock_root = Mock(spec=tk.Tk)
        mock_tk.return_value = mock_root
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_entry.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        app = QRGeneratorApp()
        
        # 初期状態を確認
        self.assertFalse(app.app_state.is_qr_generated)
        self.assertIsNone(app.app_state.current_qr_image)
        self.assertEqual(app.app_state.current_text, "")
        self.assertIsNone(app.app_state.last_error)
        
        # テスト用の画像を作成
        test_image = Image.new('RGB', (100, 100), color='white')
        
        # QR生成状態を設定
        app.app_state.set_qr_generated(test_image, "テストテキスト")
        
        # 状態が正しく更新されることを確認
        self.assertTrue(app.app_state.is_qr_generated)
        self.assertEqual(app.app_state.current_qr_image, test_image)
        self.assertEqual(app.app_state.current_text, "テストテキスト")
        self.assertIsNone(app.app_state.last_error)


if __name__ == '__main__':
    unittest.main()