"""
ステータス・フィードバックシステムのテスト

このモジュールは、StatusFeedbackSystemクラスの機能をテストします。
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tkinter as tk
from tkinter import ttk
import threading
import time

# テスト対象のモジュールをインポート
from src.status_feedback import StatusFeedbackSystem, StatusType, StatusFeedbackMixin


class TestStatusFeedbackSystem(unittest.TestCase):
    """StatusFeedbackSystemクラスのテスト"""
    
    def setUp(self):
        """各テストの前に実行"""
        # モックの親ウィジェットを作成
        self.mock_parent = Mock(spec=tk.Widget)
        
        # StatusFeedbackSystemをモックで初期化
        with patch('src.status_feedback.ttk.Frame') as mock_frame, \
             patch('src.status_feedback.ttk.Label') as mock_label, \
             patch('src.status_feedback.ttk.Progressbar') as mock_progressbar:
            
            # モックの設定
            self.mock_status_frame = Mock()
            self.mock_status_label = Mock()
            self.mock_progress_bar = Mock()
            
            mock_frame.return_value = self.mock_status_frame
            mock_label.return_value = self.mock_status_label
            mock_progressbar.return_value = self.mock_progress_bar
            
            # StatusFeedbackSystemを作成
            self.status_system = StatusFeedbackSystem(self.mock_parent)
    
    def test_initialization(self):
        """初期化のテスト"""
        # 基本的な属性が設定されていることを確認
        self.assertEqual(self.status_system.parent, self.mock_parent)
        self.assertIsNotNone(self.status_system.status_frame)
        self.assertIsNotNone(self.status_system.status_label)
        self.assertIsNotNone(self.status_system.progress_bar)
        self.assertEqual(self.status_system.current_status_type, StatusType.INFO)
        
        # 色設定が正しく初期化されていることを確認
        self.assertIn(StatusType.SUCCESS, self.status_system.status_colors)
        self.assertIn(StatusType.ERROR, self.status_system.status_colors)
        self.assertIn(StatusType.WARNING, self.status_system.status_colors)
        self.assertIn(StatusType.INFO, self.status_system.status_colors)
        self.assertIn(StatusType.LOADING, self.status_system.status_colors)
        
        # アイコン設定が正しく初期化されていることを確認
        self.assertIn(StatusType.SUCCESS, self.status_system.status_icons)
        self.assertIn(StatusType.ERROR, self.status_system.status_icons)
    
    def test_show_status_basic(self):
        """基本的なステータス表示のテスト"""
        message = "テストメッセージ"
        status_type = StatusType.INFO
        
        self.status_system.show_status(message, status_type)
        
        # ステータスラベルが正しく更新されることを確認
        expected_message = f"{self.status_system.status_icons[status_type]} {message}"
        self.mock_status_label.configure.assert_called_with(
            text=expected_message,
            foreground=self.status_system.status_colors[status_type]
        )
        
        # 現在のステータスタイプが更新されることを確認
        self.assertEqual(self.status_system.current_status_type, status_type)
    
    def test_show_success(self):
        """成功メッセージ表示のテスト"""
        message = "成功しました"
        
        with patch.object(self.status_system, 'show_status') as mock_show_status:
            self.status_system.show_success(message, auto_clear_seconds=5)
            
            mock_show_status.assert_called_once_with(message, StatusType.SUCCESS, 5)
    
    def test_show_error(self):
        """エラーメッセージ表示のテスト"""
        message = "エラーが発生しました"
        
        with patch.object(self.status_system, 'show_status') as mock_show_status:
            self.status_system.show_error(message)
            
            mock_show_status.assert_called_once_with(message, StatusType.ERROR, None)
    
    def test_show_warning(self):
        """警告メッセージ表示のテスト"""
        message = "警告です"
        
        with patch.object(self.status_system, 'show_status') as mock_show_status:
            self.status_system.show_warning(message, auto_clear_seconds=3)
            
            mock_show_status.assert_called_once_with(message, StatusType.WARNING, 3)
    
    def test_show_info(self):
        """情報メッセージ表示のテスト"""
        message = "情報です"
        
        with patch.object(self.status_system, 'show_status') as mock_show_status:
            self.status_system.show_info(message)
            
            mock_show_status.assert_called_once_with(message, StatusType.INFO, None)
    
    def test_show_loading(self):
        """ローディングメッセージ表示のテスト"""
        message = "読み込み中..."
        
        with patch.object(self.status_system, 'show_status') as mock_show_status:
            self.status_system.show_loading(message)
            
            mock_show_status.assert_called_once_with(message, StatusType.LOADING)
    
    def test_show_loading_with_progress_bar(self):
        """プログレスバー付きローディング表示のテスト"""
        message = "処理中..."
        
        self.status_system.show_status(message, StatusType.LOADING)
        
        # プログレスバーが表示されることを確認
        self.mock_progress_bar.grid.assert_called()
        self.mock_progress_bar.start.assert_called_with(10)
    
    def test_hide_progress_bar_on_non_loading_status(self):
        """非ローディング状態でプログレスバーが非表示になることのテスト"""
        # まずローディング状態にする
        self.status_system.show_status("読み込み中...", StatusType.LOADING)
        
        # 別のステータスに変更
        self.status_system.show_status("完了", StatusType.SUCCESS)
        
        # プログレスバーが停止・非表示になることを確認
        self.mock_progress_bar.stop.assert_called()
        self.mock_progress_bar.grid_remove.assert_called()
    
    def test_clear_status(self):
        """ステータスクリアのテスト"""
        # まず何かのステータスを設定
        self.status_system.show_status("テスト", StatusType.ERROR)
        
        # ステータスをクリア
        self.status_system.clear_status()
        
        # デフォルトメッセージと色に戻ることを確認
        self.mock_status_label.configure.assert_called_with(
            text="準備完了",
            foreground=self.status_system.status_colors[StatusType.INFO]
        )
        
        # プログレスバーが非表示になることを確認
        self.mock_progress_bar.stop.assert_called()
        self.mock_progress_bar.grid_remove.assert_called()
        
        # 現在のステータスタイプがINFOに戻ることを確認
        self.assertEqual(self.status_system.current_status_type, StatusType.INFO)
    
    @patch('threading.Timer')
    def test_auto_clear_timer(self, mock_timer):
        """自動クリアタイマーのテスト"""
        mock_timer_instance = Mock()
        mock_timer.return_value = mock_timer_instance
        
        # 自動クリア付きでステータスを表示
        self.status_system.show_status("テスト", StatusType.INFO, auto_clear_seconds=5)
        
        # タイマーが作成され、開始されることを確認
        mock_timer.assert_called_once_with(5, self.status_system._auto_clear_status)
        mock_timer_instance.start.assert_called_once()
    
    @patch('threading.Timer')
    def test_cancel_auto_clear_timer(self, mock_timer):
        """自動クリアタイマーのキャンセルテスト"""
        mock_timer_instance = Mock()
        mock_timer.return_value = mock_timer_instance
        
        # 自動クリア付きでステータスを表示
        self.status_system.show_status("テスト1", StatusType.INFO, auto_clear_seconds=5)
        
        # 別のステータスを表示（前のタイマーがキャンセルされるはず）
        self.status_system.show_status("テスト2", StatusType.SUCCESS)
        
        # 前のタイマーがキャンセルされることを確認
        mock_timer_instance.cancel.assert_called()
    
    def test_get_current_status(self):
        """現在のステータス情報取得のテスト"""
        message = "テストステータス"
        status_type = StatusType.WARNING
        
        # モックのcgetメソッドの戻り値を設定
        expected_display_message = f"{self.status_system.status_icons[status_type]} {message}"
        self.mock_status_label.cget.return_value = expected_display_message
        
        # ステータスを設定
        self.status_system.show_status(message, status_type)
        
        # 現在のステータス情報を取得
        status_info = self.status_system.get_current_status()
        
        # 正しい情報が返されることを確認
        self.assertEqual(status_info["type"], status_type)
        self.assertEqual(status_info["color"], self.status_system.status_colors[status_type])
        self.assertEqual(status_info["message"], expected_display_message)
    
    def test_grid_layout(self):
        """グリッドレイアウト配置のテスト"""
        kwargs = {"row": 0, "column": 0, "sticky": "ew"}
        
        self.status_system.grid(**kwargs)
        
        # ステータスフレームがグリッドに配置されることを確認
        self.mock_status_frame.grid.assert_called_with(**kwargs)
    
    def test_pack_layout(self):
        """パックレイアウト配置のテスト"""
        kwargs = {"side": "bottom", "fill": "x"}
        
        self.status_system.pack(**kwargs)
        
        # ステータスフレームがパックされることを確認
        self.mock_status_frame.pack.assert_called_with(**kwargs)
    
    def test_set_status_style(self):
        """ステータススタイルカスタマイズのテスト"""
        custom_color = "#FF0000"
        custom_icon = "★"
        
        self.status_system.set_status_style(StatusType.SUCCESS, custom_color, custom_icon)
        
        # カスタムスタイルが設定されることを確認
        self.assertEqual(self.status_system.status_colors[StatusType.SUCCESS], custom_color)
        self.assertEqual(self.status_system.status_icons[StatusType.SUCCESS], custom_icon)
    
    @patch('threading.Thread')
    def test_update_status_with_progress(self, mock_thread):
        """プログレス付きステータス更新のテスト"""
        message = "処理実行中..."
        callback = Mock()
        
        mock_thread_instance = Mock()
        mock_thread.return_value = mock_thread_instance
        
        with patch.object(self.status_system, 'show_loading') as mock_show_loading:
            self.status_system.update_status_with_progress(message, callback)
            
            # ローディング表示が呼ばれることを確認
            mock_show_loading.assert_called_once_with(message)
            
            # バックグラウンドスレッドが作成・開始されることを確認
            mock_thread.assert_called_once()
            mock_thread_instance.start.assert_called_once()
    
    def test_destroy(self):
        """リソースクリーンアップのテスト"""
        # タイマーを設定
        with patch('threading.Timer') as mock_timer:
            mock_timer_instance = Mock()
            mock_timer.return_value = mock_timer_instance
            self.status_system.show_status("テスト", auto_clear_seconds=5)
            
            # destroyを呼び出し
            self.status_system.destroy()
            
            # タイマーがキャンセルされることを確認
            mock_timer_instance.cancel.assert_called()
            
            # プログレスバーが停止されることを確認
            self.mock_progress_bar.stop.assert_called()
            
            # フレームが破棄されることを確認
            self.mock_status_frame.destroy.assert_called()


class TestStatusFeedbackMixin(unittest.TestCase):
    """StatusFeedbackMixinクラスのテスト"""
    
    def setUp(self):
        """各テストの前に実行"""
        # Mixinを使用するテストクラスを作成
        class TestClass(StatusFeedbackMixin):
            def __init__(self):
                super().__init__()
        
        self.test_instance = TestClass()
        self.mock_parent = Mock(spec=tk.Widget)
    
    @patch('src.status_feedback.StatusFeedbackSystem')
    def test_setup_status_feedback(self, mock_status_system_class):
        """ステータスフィードバックセットアップのテスト"""
        mock_status_system = Mock()
        mock_status_system_class.return_value = mock_status_system
        
        self.test_instance.setup_status_feedback(self.mock_parent)
        
        # StatusFeedbackSystemが作成されることを確認
        mock_status_system_class.assert_called_once_with(self.mock_parent)
        self.assertEqual(self.test_instance.status_system, mock_status_system)
    
    def test_mixin_methods_with_status_system(self):
        """ステータスシステムが設定されている場合のMixinメソッドテスト"""
        # モックのステータスシステムを設定
        mock_status_system = Mock()
        self.test_instance.status_system = mock_status_system
        
        # 各Mixinメソッドをテスト
        self.test_instance.show_status_message("テスト", StatusType.INFO, 5)
        mock_status_system.show_status.assert_called_with("テスト", StatusType.INFO, 5)
        
        self.test_instance.show_success_message("成功", 3)
        mock_status_system.show_success.assert_called_with("成功", 3)
        
        self.test_instance.show_error_message("エラー")
        mock_status_system.show_error.assert_called_with("エラー", None)
        
        self.test_instance.show_loading_message("読み込み中")
        mock_status_system.show_loading.assert_called_with("読み込み中")
        
        self.test_instance.clear_status_message()
        mock_status_system.clear_status.assert_called_once()
    
    def test_mixin_methods_without_status_system(self):
        """ステータスシステムが設定されていない場合のMixinメソッドテスト"""
        # ステータスシステムが設定されていない状態
        self.test_instance.status_system = None
        
        # メソッドを呼び出してもエラーが発生しないことを確認
        try:
            self.test_instance.show_status_message("テスト")
            self.test_instance.show_success_message("成功")
            self.test_instance.show_error_message("エラー")
            self.test_instance.show_loading_message("読み込み中")
            self.test_instance.clear_status_message()
        except Exception as e:
            self.fail(f"Mixinメソッドでエラーが発生しました: {e}")


class TestStatusType(unittest.TestCase):
    """StatusType列挙型のテスト"""
    
    def test_status_type_values(self):
        """StatusType列挙型の値のテスト"""
        self.assertEqual(StatusType.INFO.value, "info")
        self.assertEqual(StatusType.SUCCESS.value, "success")
        self.assertEqual(StatusType.WARNING.value, "warning")
        self.assertEqual(StatusType.ERROR.value, "error")
        self.assertEqual(StatusType.LOADING.value, "loading")
    
    def test_status_type_uniqueness(self):
        """StatusType列挙型の一意性のテスト"""
        status_types = [StatusType.INFO, StatusType.SUCCESS, StatusType.WARNING, 
                       StatusType.ERROR, StatusType.LOADING]
        
        # すべてのステータスタイプが異なることを確認
        self.assertEqual(len(status_types), len(set(status_types)))


if __name__ == '__main__':
    unittest.main()