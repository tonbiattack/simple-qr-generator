#!/usr/bin/env python3
"""
完全なワークフローテスト

このモジュールは、タスク12で実装される完全なワークフローテストを提供します。
エンドツーエンドのユーザーワークフロー、統合テスト、エラーシナリオ、
パフォーマンステストを含みます。
"""

import unittest
import time
import threading
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock
from PIL import Image
import sys
import os

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.qr_generator_app import QRGeneratorApp
from src.models import QRConfig, AppState
from src.error_handler import ErrorSeverity
from src.status_feedback import StatusType


class TestEndToEndWorkflow(unittest.TestCase):
    """エンドツーエンドのユーザーワークフローテスト"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        self.app = None
        self.test_timeout = 10  # テストタイムアウト（秒）
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            try:
                self.app.root.quit()
                self.app.root.destroy()
            except:
                pass
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_complete_user_workflow_success(self, mock_qr_display_class, mock_status_class, 
                                          mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """完全なユーザーワークフロー（成功シナリオ）のテスト"""
        # モックの設定
        mock_root = self._setup_mock_root()
        mock_tk.return_value = mock_root
        
        mock_text_input = self._setup_mock_text_input()
        mock_entry.return_value = mock_text_input
        
        mock_status_system = self._setup_mock_status_system()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = self._setup_mock_qr_display()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        
        # 1. アプリケーション起動の確認
        self.assertIsNotNone(self.app)
        self.assertIsNotNone(self.app.root)
        self.assertIsNotNone(self.app.text_input)
        self.assertIsNotNone(self.app.status_system)
        self.assertIsNotNone(self.app.qr_display)
        
        # 2. テキスト入力シミュレーション
        test_text = "https://example.com"
        mock_text_input.get.return_value = test_text
        self.app._is_placeholder_active = False
        
        # 入力変更イベントをシミュレート
        self.app._on_text_change(None)
        
        # 3. QRコード生成
        self.app._handle_generate_qr()
        
        # QRコードが生成されたことを確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        self.assertIsNotNone(self.app.app_state.current_qr_image)
        self.assertEqual(self.app.app_state.current_text, test_text)
        
        # QR表示が呼び出されたことを確認
        mock_qr_display.display_qr_code.assert_called_once()
        
        # 成功メッセージが表示されたことを確認
        mock_status_system.show_success.assert_called()
        
        # 4. クリップボードコピー（モック使用）
        with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True):
            self.app._handle_copy_to_clipboard()
            
            # コピー成功メッセージが表示されたことを確認
            mock_status_system.show_success.assert_called()
        
        # 5. 入力クリアとリセット
        self.app._clear_input_and_reset()
        
        # アプリケーション状態がリセットされたことを確認
        self.assertFalse(self.app.app_state.is_qr_generated)
        self.assertIsNone(self.app.app_state.current_qr_image)
        
        # 表示がクリアされたことを確認
        mock_qr_display.clear.assert_called_once()
    
    def _setup_mock_root(self):
        """モックルートウィンドウを設定"""
        mock_root = Mock()
        mock_root.title = Mock()
        mock_root.geometry = Mock()
        mock_root.resizable = Mock()
        mock_root.minsize = Mock(return_value=(400, 500))
        mock_root.columnconfigure = Mock()
        mock_root.rowconfigure = Mock()
        mock_root.bind = Mock()
        mock_root.update = Mock()
        mock_root.after = Mock()
        mock_root.after_idle = Mock()
        mock_root.event_generate = Mock()
        mock_root.protocol = Mock()
        mock_root.quit = Mock()
        mock_root.destroy = Mock()
        return mock_root
    
    def _setup_mock_text_input(self):
        """モックテキスト入力を設定"""
        mock_text_input = Mock()
        mock_text_input.get = Mock()
        mock_text_input.delete = Mock()
        mock_text_input.insert = Mock()
        mock_text_input.configure = Mock()
        mock_text_input.bind = Mock()
        mock_text_input.focus_set = Mock()
        mock_text_input.select_range = Mock()
        return mock_text_input
    
    def _setup_mock_status_system(self):
        """モックステータスシステムを設定"""
        mock_status_system = Mock()
        mock_status_system.show_error = Mock()
        mock_status_system.show_warning = Mock()
        mock_status_system.show_success = Mock()
        mock_status_system.show_info = Mock()
        mock_status_system.show_loading = Mock()
        mock_status_system.clear_status = Mock()
        mock_status_system.get_current_status = Mock(return_value={'type': 'info'})
        return mock_status_system
    
    def _setup_mock_qr_display(self):
        """モックQR表示を設定"""
        mock_qr_display = Mock()
        mock_qr_display.display_qr_code = Mock()
        mock_qr_display.clear = Mock()
        mock_qr_display.show_placeholder = Mock()
        return mock_qr_display


class TestQRGenerationToClipboardIntegration(unittest.TestCase):
    """QR生成からクリップボードコピーまでの統合テスト"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        self.app = None
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            try:
                self.app.root.quit()
                self.app.root.destroy()
            except:
                pass
    
    def _setup_complete_mock_app(self, text_input_value="test"):
        """完全なモックアプリケーションを設定"""
        with patch('src.qr_generator_app.tk.Tk') as mock_tk, \
             patch('src.qr_generator_app.ttk.Frame') as mock_frame, \
             patch('src.qr_generator_app.ttk.Label') as mock_label, \
             patch('src.qr_generator_app.ttk.Entry') as mock_entry, \
             patch('src.qr_generator_app.ttk.Button') as mock_button, \
             patch('src.qr_generator_app.StatusFeedbackSystem') as mock_status_class, \
             patch('src.qr_generator_app.QRDisplayComponent') as mock_qr_display_class:
            
            # モックルートの設定
            mock_root = Mock()
            mock_root.title = Mock()
            mock_root.geometry = Mock()
            mock_root.resizable = Mock()
            mock_root.minsize = Mock(return_value=(400, 500))
            mock_root.columnconfigure = Mock()
            mock_root.rowconfigure = Mock()
            mock_root.bind = Mock()
            mock_root.update = Mock()
            mock_root.after = Mock()
            mock_root.after_idle = Mock()
            mock_root.protocol = Mock()
            mock_root.quit = Mock()
            mock_root.destroy = Mock()
            mock_tk.return_value = mock_root
            
            # その他のモック設定
            mock_text_input = Mock()
            mock_text_input.get = Mock(return_value=text_input_value)
            mock_text_input.delete = Mock()
            mock_text_input.insert = Mock()
            mock_text_input.configure = Mock()
            mock_text_input.bind = Mock()
            mock_text_input.focus_set = Mock()
            mock_text_input.select_range = Mock()
            mock_entry.return_value = mock_text_input
            
            mock_status_system = Mock()
            mock_status_system.show_error = Mock()
            mock_status_system.show_warning = Mock()
            mock_status_system.show_success = Mock()
            mock_status_system.show_info = Mock()
            mock_status_system.show_loading = Mock()
            mock_status_system.clear_status = Mock()
            mock_status_system.get_current_status = Mock(return_value={'type': 'info'})
            mock_status_class.return_value = mock_status_system
            
            mock_qr_display = Mock()
            mock_qr_display.display_qr_code = Mock()
            mock_qr_display.clear = Mock()
            mock_qr_display.show_placeholder = Mock()
            mock_qr_display_class.return_value = mock_qr_display
            
            mock_frame.return_value = Mock()
            mock_label.return_value = Mock()
            mock_button.return_value = Mock()
            
            # アプリケーションを作成
            app = QRGeneratorApp()
            app.root = mock_root
            app.text_input = mock_text_input
            app.status_system = mock_status_system
            app.qr_display = mock_qr_display
            
            return app, mock_status_system, mock_qr_display
    
    def test_qr_generation_to_clipboard_integration(self):
        """QR生成からクリップボードコピーまでの統合テスト"""
        # モックアプリケーションを設定
        self.app, mock_status_system, mock_qr_display = self._setup_complete_mock_app("https://integration-test.com")
        self.app._is_placeholder_active = False
        
        # 1. QRコード生成
        self.app._handle_generate_qr()
        
        # 生成が成功したことを確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        self.assertIsNotNone(self.app.app_state.current_qr_image)
        
        # 生成されたQRコードがPIL Imageであることを確認
        self.assertIsInstance(self.app.app_state.current_qr_image, Image.Image)
        
        # 2. クリップボードサービスの可用性をテスト
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
            clipboard_available = self.app.clipboard_service.is_clipboard_available()
            self.assertTrue(clipboard_available)
            
            # 3. クリップボードコピー
            with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True) as mock_copy:
                self.app._handle_copy_to_clipboard()
                
                # コピーメソッドが正しい画像で呼び出されたことを確認
                mock_copy.assert_called_once_with(self.app.app_state.current_qr_image)
                
                # 成功メッセージが表示されたことを確認
                mock_status_system.show_success.assert_called()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_clipboard_unavailable_scenario(self, mock_qr_display_class, mock_status_class, 
                                          mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """クリップボード利用不可シナリオのテスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_text_input.get = Mock(return_value="test text")
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = False
        
        # QRコードを生成
        self.app._handle_generate_qr()
        self.assertTrue(self.app.app_state.is_qr_generated)
        
        # クリップボードが利用不可の場合をテスト
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=False):
            self.app._handle_copy_to_clipboard()
            
            # エラーメッセージが表示されたことを確認
            mock_status_system.show_error.assert_called()


class TestErrorScenarioIntegration(unittest.TestCase):
    """エラーシナリオの統合テスト"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        self.app = None
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            try:
                self.app.root.quit()
                self.app.root.destroy()
            except:
                pass
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_empty_input_error_scenario(self, mock_qr_display_class, mock_status_class, 
                                      mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """空入力エラーシナリオの統合テスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_text_input.get = Mock(return_value="")
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = True
        
        # 空入力でQR生成を試行
        self.app._handle_generate_qr()
        
        # QRコードが生成されていないことを確認
        self.assertFalse(self.app.app_state.is_qr_generated)
        
        # エラーメッセージが表示されたことを確認
        mock_status_system.show_error.assert_called()
        call_args = mock_status_system.show_error.call_args[0]
        self.assertIn("テキストを入力してください", call_args[0])
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_qr_generation_error_scenario(self, mock_qr_display_class, mock_status_class, 
                                        mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """QR生成エラーシナリオの統合テスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_text_input.get = Mock(return_value="test text")
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = False
        
        # QR生成でエラーが発生するようにモック
        with patch.object(self.app.qr_generator, 'generate_qr_code', side_effect=Exception("QR生成エラー")):
            self.app._handle_generate_qr()
            
            # QRコードが生成されていないことを確認
            self.assertFalse(self.app.app_state.is_qr_generated)
            
            # エラーメッセージが表示されたことを確認
            mock_status_system.show_error.assert_called()
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_clipboard_copy_error_scenario(self, mock_qr_display_class, mock_status_class, 
                                         mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """クリップボードコピーエラーシナリオの統合テスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_text_input.get = Mock(return_value="test text")
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = False
        
        # QRコードを生成
        self.app._handle_generate_qr()
        self.assertTrue(self.app.app_state.is_qr_generated)
        
        # クリップボードコピーでエラーが発生するようにモック
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
            with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', side_effect=Exception("クリップボードエラー")):
                self.app._handle_copy_to_clipboard()
                
                # エラーメッセージが表示されたことを確認
                mock_status_system.show_error.assert_called()


class TestPerformanceIntegration(unittest.TestCase):
    """パフォーマンステスト（起動時間、生成速度）"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        self.app = None
        self.performance_threshold = {
            'startup_time': 3.0,  # 3秒以内
            'generation_time': 1.0,  # 1秒以内
            'multiple_generation_time': 5.0  # 5回生成で5秒以内
        }
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            try:
                self.app.root.quit()
                self.app.root.destroy()
            except:
                pass
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_application_startup_performance(self, mock_qr_display_class, mock_status_class, 
                                           mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """アプリケーション起動パフォーマンステスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # 起動時間を測定
        start_time = time.time()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        
        end_time = time.time()
        startup_time = end_time - start_time
        
        # 起動時間が閾値以内であることを確認
        self.assertLess(startup_time, self.performance_threshold['startup_time'],
                       f"起動時間が閾値を超えました: {startup_time:.2f}秒 > {self.performance_threshold['startup_time']}秒")
        
        print(f"アプリケーション起動時間: {startup_time:.3f}秒")
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_qr_generation_performance(self, mock_qr_display_class, mock_status_class, 
                                     mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """QRコード生成パフォーマンステスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_text_input.get = Mock(return_value="https://performance-test.com")
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = False
        
        # QR生成時間を測定
        start_time = time.time()
        
        self.app._handle_generate_qr()
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # 生成時間が閾値以内であることを確認
        self.assertLess(generation_time, self.performance_threshold['generation_time'],
                       f"QR生成時間が閾値を超えました: {generation_time:.2f}秒 > {self.performance_threshold['generation_time']}秒")
        
        # QRコードが正常に生成されたことを確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        
        print(f"QRコード生成時間: {generation_time:.3f}秒")
    
    @patch('src.qr_generator_app.tk.Tk')
    @patch('src.qr_generator_app.ttk.Frame')
    @patch('src.qr_generator_app.ttk.Label')
    @patch('src.qr_generator_app.ttk.Entry')
    @patch('src.qr_generator_app.ttk.Button')
    @patch('src.qr_generator_app.StatusFeedbackSystem')
    @patch('src.qr_generator_app.QRDisplayComponent')
    def test_multiple_qr_generation_performance(self, mock_qr_display_class, mock_status_class, 
                                              mock_button, mock_entry, mock_label, mock_frame, mock_tk):
        """複数QRコード生成パフォーマンステスト"""
        # モックの設定
        mock_root = Mock(spec=tk.Tk)
        mock_root.update = Mock()
        mock_tk.return_value = mock_root
        
        mock_text_input = Mock()
        mock_entry.return_value = mock_text_input
        
        mock_status_system = Mock()
        mock_status_class.return_value = mock_status_system
        
        mock_qr_display = Mock()
        mock_qr_display_class.return_value = mock_qr_display
        
        mock_frame.return_value = Mock()
        mock_label.return_value = Mock()
        mock_button.return_value = Mock()
        
        # アプリケーションを初期化
        self.app = QRGeneratorApp()
        self.app.root = mock_root
        self.app.text_input = mock_text_input
        self.app.status_system = mock_status_system
        self.app.qr_display = mock_qr_display
        self.app._is_placeholder_active = False
        
        # 複数のテキストでQR生成時間を測定
        test_texts = [
            "https://example1.com",
            "テストメッセージ1",
            "Test Message 2",
            "日本語テキスト",
            "1234567890"
        ]
        
        total_start_time = time.time()
        
        for i, text in enumerate(test_texts):
            mock_text_input.get.return_value = text
            self.app._handle_generate_qr()
            
            # 各生成が成功したことを確認
            self.assertTrue(self.app.app_state.is_qr_generated, f"QR生成 #{i+1} が失敗しました")
        
        total_end_time = time.time()
        total_time = total_end_time - total_start_time
        
        # 総時間が閾値以内であることを確認
        self.assertLess(total_time, self.performance_threshold['multiple_generation_time'],
                       f"複数QR生成時間が閾値を超えました: {total_time:.2f}秒 > {self.performance_threshold['multiple_generation_time']}秒")
        
        print(f"複数QRコード生成時間（{len(test_texts)}回）: {total_time:.3f}秒")
        print(f"平均生成時間: {total_time/len(test_texts):.3f}秒")


if __name__ == '__main__':
    # テストスイートを作成
    test_suite = unittest.TestSuite()
    
    # エンドツーエンドワークフローテスト
    test_suite.addTest(unittest.makeSuite(TestEndToEndWorkflow))
    
    # QR生成からクリップボードコピーまでの統合テスト
    test_suite.addTest(unittest.makeSuite(TestQRGenerationToClipboardIntegration))
    
    # エラーシナリオ統合テスト
    test_suite.addTest(unittest.makeSuite(TestErrorScenarioIntegration))
    
    # パフォーマンステスト
    test_suite.addTest(unittest.makeSuite(TestPerformanceIntegration))
    
    # テストランナーを作成して実行
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # 結果サマリーを表示
    print(f"\n{'='*60}")
    print("完全なワークフローテスト結果サマリー")
    print(f"{'='*60}")
    print(f"実行テスト数: {result.testsRun}")
    print(f"失敗: {len(result.failures)}")
    print(f"エラー: {len(result.errors)}")
    print(f"成功率: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%" if result.testsRun > 0 else "0%")
    
    if result.failures:
        print(f"\n失敗したテスト:")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print(f"\nエラーが発生したテスト:")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    # 終了コード
    sys.exit(0 if result.wasSuccessful() else 1)